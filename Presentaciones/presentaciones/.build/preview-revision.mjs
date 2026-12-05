import fs from 'node:fs/promises';import path from 'node:path';import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-737-0_26.1112.737.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const {chromium}=await import(pathToFileURL(rt+'/playwright/index.mjs'));
const b=await chromium.launch({headless:true,executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',args:['--disable-gpu']});const page=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});
const dir=path.resolve('Presentaciones/presentaciones/.build');for(let i=1;i<=20;i++){let stem='revision-'+String(i).padStart(2,'0');await page.goto(pathToFileURL(path.join(dir,stem+'.html')).href);await page.screenshot({path:path.join(dir,stem+'.png')});}await b.close();console.log('Previewed 20');

