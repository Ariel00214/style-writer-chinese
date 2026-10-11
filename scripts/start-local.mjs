import{spawn,spawnSync}from'node:child_process';import{existsSync}from'node:fs';
const check=(cmd,args)=>spawnSync(cmd,args,{stdio:'ignore'}).status===0;
const python=check('py',['-3','--version'])?['py','-3']:check('python',['--version'])?['python']:null;
const missing=[];if(!check('node',['--version']))missing.push('Node.js');if(!python)missing.push('Python 3.11+');
if(missing.length){console.error('缺少运行环境：'+missing.join('、'));console.error('安装后再次执行 npm run start-local。');process.exit(1)}
if(!existsSync('frontend/node_modules')){console.error('前端依赖未安装：npm install --prefix frontend');process.exit(1)}
if(!existsSync('.env'))console.warn('提示：未找到 .env，将使用内置本地文风引擎；配置 LLM_API_KEY 可启用深度语义改写。');
const back=spawn(python[0],[...python.slice(1),'-m','uvicorn','backend.main:app','--reload','--port','8000'],{stdio:'inherit'});const front=spawn('npm',['--prefix','frontend','run','dev'],{stdio:'inherit',shell:process.platform==='win32'});
const stop=()=>{back.kill();front.kill();process.exit()};process.on('SIGINT',stop);process.on('SIGTERM',stop);

