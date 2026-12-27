import fs from 'node:fs';
import path from 'node:path';
const root=process.argv[2]||'/app';
const contact='info@dalstonlabs.es';
const documents=['apps/web/src/app/privacidad/page.tsx','apps/web/src/app/condiciones/page.tsx','apps/web/src/components/LegalDoc.tsx','apps/android/play/web/privacidad.html'];
let changed=0;
for(const name of documents){
  const file=path.join(root,name);
  if(!fs.existsSync(file)){if(name.startsWith('apps/web/'))throw Error('Missing legal document: '+name);continue;}
  const before=fs.readFileSync(file,'utf8');
  const after=before.replace(/\b(?:leila|hola)(?:@|%40|&#64;)(?:dalstonlabs|crowdpixel)\.es/gi,contact);
  if(!after.includes(contact))throw Error('Missing legal contact: '+name);
  if(before!==after){fs.writeFileSync(file,after);changed++;}
}
console.log('Legal documents updated:',changed);
