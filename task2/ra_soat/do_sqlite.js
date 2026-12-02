const sqlite3=require((process.env.SUT_DIR||__dirname+'/../../../../eshop-sut-main')+'/backend/node_modules/sqlite3') /* bản gốc: đường dẫn tuyệt đối /home/npdinh/study/Homeworks/eshop-sut-main/backend/node_modules/sqlite3 */;
const fs=require('fs');
function run(name,pragmas,N){return new Promise(res=>{
  const f=__dirname+'/bench_'+name+'.sqlite'; for(const s of ['','-wal','-shm','-journal']) try{fs.unlinkSync(f+s)}catch(e){}
  const db=new sqlite3.Database(f,()=>{db.serialize(()=>{
    for(const p of pragmas) db.run(p);
    db.run('CREATE TABLE orders (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,total_amount INTEGER,status TEXT,shipping_address TEXT,created_at DATETIME DEFAULT CURRENT_TIMESTAMP)');
    db.run('CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,email TEXT,password TEXT,login_attempts INTEGER DEFAULT 0,locked_until DATETIME)');
    db.run('BEGIN'); for(let i=0;i<3500;i++) db.run('INSERT INTO users(name,email,password) VALUES(?,?,?)',['User '+i,'user'+i+'@test.com','Password123']); db.run('COMMIT',()=>{
      db.parallelize(()=>{
      let done=0;const t0=process.hrtime.bigint();
      for(let i=0;i<N;i++) db.run('INSERT INTO orders (user_id,total_amount,status,shipping_address) VALUES (?,?,?,?)',[i%3500,1000,'pending','123 Test'],()=>{ if(++done===N){const dt=Number(process.hrtime.bigint()-t0)/1e9; 
        let d2=0;const t1=process.hrtime.bigint();const M=3000;
        for(let j=0;j<M;j++) db.get('SELECT * FROM users WHERE email = ?',['user'+(j%3500)+'@test.com'],()=>{ if(++d2===M){const dt2=Number(process.hrtime.bigint()-t1)/1e9; console.log(name,'inserts/s',(N/dt).toFixed(0),'ms/insert',(dt/N*1000).toFixed(2),'| email lookup ms',(dt2/M*1000).toFixed(3)); db.close(()=>res());}});
      }});
      });
    });
  });});
});}
(async()=>{ await run('default',[],3000); await run('wal',['PRAGMA journal_mode=WAL','PRAGMA synchronous=NORMAL'],3000); await run('default2',[],3000);})();
