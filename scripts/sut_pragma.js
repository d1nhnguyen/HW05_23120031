// In ra một dòng JSON về chế độ ghi của SQLite ở backend đang chạy.
// Dùng:  node scripts/sut_pragma.js <SUT_DIR> <file log của backend>
//   journal_mode              đọc từ chính file database.sqlite của backend, qua một kết nối chỉ đọc
//                             (chế độ WAL được lưu trong file, nên kết nối khác đọc ra đúng giá trị backend đang dùng)
//   synchronous_backend_log   giá trị backend tự in ra lúc khởi động (dòng "PRAGMA journal_mode=... synchronous=...");
//                             null nếu backend không in, tức backend không đặt PRAGMA nào (bản gốc)
//   synchronous_lib_default   giá trị một kết nối mới của cùng thư viện sqlite3 nhận khi không đặt gì;
//                             synchronous là thuộc tính của từng kết nối nên KHÔNG đọc được từ ngoài tiến trình backend,
//                             với backend gốc thì đây là giá trị nó đang dùng
//   wal_file                  có file database.sqlite-wal cạnh DB hay không
// Ý nghĩa số: synchronous 0 = OFF, 1 = NORMAL, 2 = FULL, 3 = EXTRA.
const fs = require('fs');
const path = require('path');
const sut = process.argv[2];
const logFile = process.argv[3];
const backend = path.join(sut, 'backend');
const sqlite3 = require(path.join(backend, 'node_modules', 'sqlite3'));
const dbFile = path.join(backend, 'database.sqlite');
const out = { journal_mode: null, journal_mode_backend_log: null, synchronous_backend_log: null,
              synchronous_lib_default: null, wal_file: fs.existsSync(dbFile + '-wal') };
try {
  const m = fs.readFileSync(logFile, 'utf8').match(/PRAGMA journal_mode=(\w+) synchronous=(\w+)/);
  if (m) { out.journal_mode_backend_log = m[1]; out.synchronous_backend_log = Number(m[2]); }
} catch (e) { /* không có log */ }
const ro = new sqlite3.Database(dbFile, sqlite3.OPEN_READONLY, (err) => {
  const done = () => {
    const mem = new sqlite3.Database(':memory:', () => mem.get('PRAGMA synchronous', (e, r) => {
      out.synchronous_lib_default = r ? r.synchronous : null;
      mem.close(() => console.log(JSON.stringify(out)));
    }));
  };
  if (err) return done();
  ro.get('PRAGMA journal_mode', (e, r) => { out.journal_mode = r ? r.journal_mode : null; ro.close(done); });
});
