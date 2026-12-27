"""One row per performance, with aggregated receipts. No spectator identifiers on disk."""

import json, logging, os, re, threading, time
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
import stripe
import store as s

effects = [
    "solid",
    "pulse",
    "heart",
    "stars",
    "flash",
    "fade",
    "strobe",
    "music",
    "blackout",
]
locks = [threading.RLock() for _ in range(64)]


def lock(key):
    return locks[hash(key) % len(locks)]


def init(db):
    db.executescript("""
 CREATE TABLE IF NOT EXISTS scripts(booking TEXT PRIMARY KEY, cues TEXT);
 CREATE TABLE IF NOT EXISTS shows(id INTEGER PRIMARY KEY,booking TEXT,mode TEXT,venue TEXT,zone TEXT,
 started REAL,ended REAL,reason TEXT,peak INTEGER DEFAULT 0,queue TEXT DEFAULT '[]',due REAL);
 CREATE INDEX IF NOT EXISTS show_owner ON shows(booking,started);
 CREATE UNIQUE INDEX IF NOT EXISTS show_active ON shows(booking) WHERE ended IS NULL;
 CREATE TABLE IF NOT EXISTS cues(id INTEGER PRIMARY KEY,show INTEGER,at REAL,effect TEXT,color TEXT,
 duration INTEGER,connected INTEGER,command TEXT UNIQUE,sent INTEGER DEFAULT 0,shown INTEGER DEFAULT 0);
 CREATE INDEX IF NOT EXISTS cue_show ON cues(show);
 CREATE TABLE IF NOT EXISTS samples(show INTEGER,at REAL,connected INTEGER,PRIMARY KEY(show,at));
 CREATE TABLE IF NOT EXISTS incidents(show INTEGER,at REAL,reason TEXT,PRIMARY KEY(show,reason));
 CREATE TABLE IF NOT EXISTS refunds(booking TEXT PRIMARY KEY,status TEXT,reference TEXT);
 """)


def script(db, key):
    row = db.execute("SELECT cues FROM scripts WHERE booking=?", (key,)).fetchone()
    return json.loads(row[0]) if row else []


def save(db, r, d):
    q = d["cues"]
    s.check(isinstance(q, list) and len(q) <= 100 and time.time() < r["ends"])
    for c in q:
        s.check(
            set(c) == {"effect", "color", "duration"}
            and c["effect"] in effects
            and c["effect"] != "music"
            and re.fullmatch("#[a-fA-F0-9]{6}", c["color"])
            and type(c["duration"]) == int
            and 1 <= c["duration"] <= 60,
            "Cada paso debe durar entre 1 y 60 segundos.",
        )
    db.execute("INSERT OR REPLACE INTO scripts VALUES(?,?)", (r["id"], json.dumps(q)))
    return {}


def reports(db, key):
    result = []
    for row in db.execute(
        "SELECT * FROM shows WHERE booking=? ORDER BY started DESC", (key,)
    ):
        run = dict(row)
        run.pop("queue")
        run["cues"] = [
            dict(c)
            for c in db.execute(
                "SELECT * FROM cues WHERE show=? ORDER BY id", (row["id"],)
            )
        ]
        run["samples"] = [
            dict(t)
            for t in db.execute(
                "SELECT at,connected FROM samples WHERE show=? ORDER BY at",
                (row["id"],),
            )
        ]
        run["alerts"] = [
            dict(a)
            for a in db.execute(
                "SELECT * FROM incidents WHERE show=? ORDER BY at", (row["id"],)
            )
        ]
        result.append(run)
    refund = db.execute("SELECT * FROM refunds WHERE booking=?", (key,)).fetchone()
    return {"runs": result, "refund": dict(refund) if refund else None}


def alert(db, run, reason, confirmed=False):
    key = run["booking"]
    if db.execute(
        "INSERT OR IGNORE INTO incidents VALUES(?,?,?)",
        (run["id"], time.time(), reason),
    ).rowcount:
        db.execute(
            "INSERT OR IGNORE INTO deliveries(booking,kind,due) VALUES(?,?,?)",
            (key, "Alerta " + str(run["id"]), time.time()),
        )
        if confirmed and run["mode"] == "Directo":
            db.execute("INSERT OR IGNORE INTO refunds VALUES(?,'review',NULL)", (key,))


def refund_test():
    # Production money movement is deliberately disabled until guarantee rules are approved.
    key = os.getenv("STRIPE_SECRET_KEY", "")
    if not key.startswith("sk_test_") or os.getenv("LITE_REFUND_TEST") != "1":
        return
    with s.tx() as db:
        row = db.execute(
            "SELECT b.* FROM refunds f JOIN bookings b ON f.booking=b.id WHERE f.status='review' AND b.state='paid' LIMIT 1"
        ).fetchone()
    if not row:
        return
    refund = stripe.Refund.create(
        api_key=key, payment_intent=row["payment"], idempotency_key="auto-" + row["id"]
    )
    with s.tx() as db:
        db.execute(
            "UPDATE refunds SET status=?,reference=? WHERE booking=?",
            (refund.status, refund.id, row["id"]),
        )
        if refund.status in ("succeeded", "pending"):
            db.execute(
                "INSERT OR IGNORE INTO deliveries(booking,kind,due) VALUES(?, 'Devolución de prueba',?)",
                (row["id"], time.time()),
            )


def active(db, key):
    return db.execute(
        "SELECT * FROM shows WHERE booking=? AND ended IS NULL", (key,)
    ).fetchone()


def end(db, run, reason, at):
    db.execute(
        "UPDATE shows SET ended=?,reason=?,due=NULL WHERE id=?", (at, reason, run["id"])
    )


def run_action(r, d, auto=False):
    key = r["id"]
    with lock(key):
        with s.tx() as db:
            r = s.booking(db, key)
            now = time.time()
            run = active(db, key)
            if auto and (not run or run["due"] is None or run["due"] > now):
                return
            if auto:
                d = {"sid": r["controller"], "action": "next"}
            if run and (
                r["leased"] <= now
                or r["ends"] <= now
                or r["state"] != "paid"
                or s.dashboard(r)["mode"] != run["mode"]
            ):
                alert(
                    db, run, "Fin de vigencia o pérdida de control. Revisar la sesión."
                )
                end(
                    db,
                    run,
                    "Cierre automático",
                    max(run["started"], min(now, r["leased"], r["ends"])),
                )
                run = None
                if auto:
                    return
            action = d["action"]
            queue = None
            finishing = action in ("stop", "close")
            if action == "play" or auto:
                queue = json.loads(run["queue"]) if auto else script(db, key)
                s.check(auto or queue, "Guarda una escaleta primero.")
                if queue:
                    item = queue.pop(0)
                    d = {**d, **item, "action": item["effect"]}
                else:
                    finishing = True
                    d["action"] = "blackout"
            elif action == "stop":
                d["action"] = "blackout"
            elif action not in ["open", "sync", "close"]:
                s.check(action in effects)
                queue = []
            duration = d.get("duration", 0)
            s.check(type(duration) == int and 0 <= duration <= 60)
            if action == "open" and run and run["due"] is not None:
                raise ValueError("Hay una escaleta en curso.")
        try:
            stats = s.dispatch(r, d, auto)
        except (OSError, TimeoutError) as err:
            with s.tx() as db:
                if run or (d["action"] in effects and not finishing):
                    if not run:
                        run = create_run(db, r, now)
                    confirmed = (
                        isinstance(err, HTTPError)
                        and err.code == 500
                        and d["action"] in effects
                        and not finishing
                    )
                    alert(
                        db,
                        run,
                        "Error interno del motor al lanzar un efecto"
                        if confirmed
                        else "Sin respuesta válida del motor. Revisar conexión.",
                        confirmed,
                    )
                    if d["action"] in effects:
                        db.execute(
                            "INSERT INTO cues(show,at,effect,color,duration) VALUES(?,?,?,?,?)",
                            (run["id"], now, d["action"], d.get("color"), duration),
                        )
                    end(db, run, "Interrupción", time.time())
                db.execute("UPDATE bookings SET leased=0 WHERE id=?", (key,))
            raise
        with s.tx() as db:
            n = stats["connected"]
            for frame in stats.get("frames", []):
                db.execute(
                    "UPDATE cues SET shown=max(shown,?),sent=? WHERE command=? AND show IN (SELECT id FROM shows WHERE booking=?)",
                    (frame["shown"], frame["sent"], key + frame["id"], key),
                )
            if (
                not run
                and d["action"] in effects
                and not finishing
                and (d["action"] != "blackout" or action == "play")
            ):
                run = create_run(db, r, now)
            if run:
                db.execute(
                    "UPDATE shows SET peak=max(peak,?) WHERE id=?",
                    (max(n, stats.get("peak", 0)), run["id"]),
                )
                if not finishing or action == "stop":
                    db.execute("INSERT INTO samples VALUES(?,?,?)", (run["id"], now, n))
                if stats.get("command"):
                    sent = next(
                        (
                            x["sent"]
                            for x in stats["frames"]
                            if x["id"] == stats["command"]
                        ),
                        0,
                    )
                    db.execute(
                        "INSERT INTO cues(show,at,effect,color,duration,connected,command,sent) VALUES(?,?,?,?,?,?,?,?)",
                        (
                            run["id"],
                            now,
                            d["action"],
                            d.get("color", "#00ffee"),
                            duration,
                            n,
                            key + stats["command"],
                            sent,
                        ),
                    )
                if queue is not None:
                    db.execute(
                        "UPDATE shows SET queue=?,due=? WHERE id=?",
                        (
                            json.dumps(queue),
                            time.time() + duration if duration else None,
                            run["id"],
                        ),
                    )
                if finishing:
                    end(
                        db,
                        run,
                        "Fin de escaleta" if auto else "Fin manual",
                        time.time(),
                    )
                if not finishing and run["peak"] >= 5 and n < run["peak"] * 0.3:
                    alert(
                        db,
                        run,
                        "Descenso de más del 70 % de conexiones. Revisar red y sala.",
                    )
                if db.execute(
                    "SELECT 1 FROM cues WHERE show=? AND at<? AND sent>=3 AND shown=0 AND effect!='blackout'",
                    (run["id"], now - 5),
                ).fetchone():
                    alert(
                        db,
                        run,
                        "Efecto sin confirmaciones de pantalla. Revisar antes de atribuir la causa.",
                    )
            return {
                "connected": n,
                "mode": stats["mode"],
                "capacity": stats["capacity"],
                "active": bool(run and not finishing),
                "current": db.execute(
                    "SELECT effect FROM cues WHERE show=? ORDER BY id DESC LIMIT 1",
                    (run["id"],),
                ).fetchone()[0]
                if run and not finishing
                else None,
                "elapsed": round(time.time() - run["started"])
                if run and not finishing
                else 0,
                "alerts": []
                if not run
                else [
                    x[0]
                    for x in db.execute(
                        "SELECT reason FROM incidents WHERE show=?", (run["id"],)
                    )
                ],
            }


def create_run(db, r, now):
    data = json.loads(r["data"])
    db.execute(
        "INSERT INTO shows(booking,mode,venue,zone,started) VALUES(?,?,?,?,?)",
        (
            r["id"],
            s.dashboard(r)["mode"],
            data["venue"] + " · " + data["city"],
            data["zone"],
            now,
        ),
    )
    return active(db, r["id"])


def tick(r):
    try:
        with s.tx() as db:
            row = s.booking(db, r["id"])
            run = active(db, r["id"])
            if not run:
                return
            if (
                row["leased"] <= time.time()
                or row["ends"] <= time.time()
                or row["state"] != "paid"
            ):
                alert(db, run, "Control desconectado o licencia finalizada.")
                end(
                    db,
                    run,
                    "Cierre automático",
                    max(run["started"], min(time.time(), row["leased"], row["ends"])),
                )
                return
        run_action(row, {}, True)
    except Exception as e:
        logging.error("Cue error %s", type(e).__name__)


def loop():
    pool = ThreadPoolExecutor(max_workers=8)
    tasks = {}
    while True:
        try:
            with s.tx() as db:
                rows = db.execute(
                    """SELECT b.id FROM shows a JOIN bookings b ON a.booking=b.id WHERE a.ended IS NULL AND (a.due<=? OR b.leased<=? OR b.ends<=? OR b.state!='paid')""",
                    (time.time(), time.time(), time.time()),
                ).fetchall()
            tasks = {k: v for k, v in tasks.items() if not v.done()}
            for row in rows:
                if row["id"] not in tasks:
                    tasks[row["id"]] = pool.submit(tick, row)
        except Exception as e:
            logging.error("Scheduler %s", type(e).__name__)
        time.sleep(0.1)
