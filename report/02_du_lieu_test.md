# Dữ liệu test và script chuẩn bị

Bước này tạo script điều khiển SUT, script nạp dữ liệu và bốn file CSV cho JMeter. Chưa có test plan JMeter.

Các lựa chọn dưới đây dựa trên [báo cáo khảo sát endpoint](01_khao_sat_endpoint.md); số mục trong ngoặc trỏ về báo cáo đó.

## 1. Thành phần

| File | Vai trò |
|---|---|
| [`scripts/sut.sh`](../scripts/sut.sh) | `start`, `stop`, `reset`, `status` cho backend |
| [`scripts/seed.py`](../scripts/seed.py) | Đăng ký tài khoản, nạp sản phẩm, sinh CSV |
| [`scripts/verify_data.py`](../scripts/verify_data.py) | Kiểm chứng dữ liệu bằng lệnh gọi thật |
| [`data/users.csv`](../data/users.csv) | Tài khoản luồng chính (script sinh) |
| [`data/lockout_users.csv`](../data/lockout_users.csv) | Tài khoản nhánh đăng nhập sai (script sinh) |
| [`data/search.csv`](../data/search.csv) | Từ khóa tìm kiếm (viết tay) |
| [`data/orders.csv`](../data/orders.csv) | Dữ liệu đặt hàng (script sinh) |
| [`evidence/du_lieu/chay_kiem_chung.log`](../evidence/du_lieu/chay_kiem_chung.log) | Toàn bộ lệnh và output của các lần chạy trong báo cáo này |

Quy trình trước mỗi lần chạy test:

```
scripts/sut.sh reset          # tắt, bật lại backend; DB về seed gốc
python3 scripts/seed.py 1000  # nạp dữ liệu test, sinh lại CSV
python3 scripts/verify_data.py
```

Một lần reset cộng seed mất khoảng 8 giây trên máy này (đo một lần: `real 0m8.127s`).

## 2. Quyết định thiết kế và lý do

### 2.1 Tài khoản

| | Giá trị | Lý do |
|---|---|---|
| Luồng chính | N = 1000 (tham số của script) | Giỏ hàng gắn với user id, nên mỗi người dùng ảo cần một tài khoản riêng (mục 4.2). Seed gốc chỉ có một tài khoản người dùng thường (mục 3.1). |
| Nhánh đăng nhập sai | 20, tách khỏi luồng chính | Sai hai lần là khóa 180 giây, và đang khóa thì mật khẩu đúng cũng nhận 403 (mục 2.2). Nếu dùng chung, luồng chính sẽ hỏng ở bước đăng nhập. |

- **N chưa phải con số cuối.** Số thread lớn nhất của Stress và Spike chỉ biết sau bước dò điểm gãy. Điều kiện phải thỏa trước khi chạy: số thread lớn nhất nhỏ hơn N; nếu không thì seed lại với N lớn hơn.
- **Mỗi tài khoản một mật khẩu khác nhau** (`Hw05!Pw0001` … `Hw05!Pw1000`). Nếu JMeter ghép lệch dòng email với mật khẩu, lỗi lộ ra ngay bằng 401 thay vì bị che do mọi tài khoản dùng chung mật khẩu.
- **Email mang tiền tố `hw05_`** để script nhận ra dữ liệu do chính nó tạo.
- **`wrong_password` cố định (`SaiMatKhau!`)** và khác mật khẩu thật của nhóm này (`Hw05!Lk01` …).

### 2.2 Sản phẩm

Nạp thêm 200 sản phẩm qua `POST /api/products`, tổng cộng 205. Với 5 sản phẩm gốc, tìm kiếm và xem chi tiết gần như không tạo việc cho DB (mục 4.2).

- **Danh sách cố định, không ngẫu nhiên:** 8 loại hàng × 5 hãng × 5 mẫu, khai báo trong `CATALOG` của `seed.py`. Ví dụ: `Điện thoại Samsung Galaxy A15`, `Laptop Dell Inspiron 3520`, `Chuột không dây Logitech M331`.
- **Nạp tuần tự, không song song**, để id được cấp theo đúng thứ tự ở mọi lần chạy.
- **`product_id` trong CSV lấy từ id mà API trả về**, không giả định dải id.
- **Tên không chứa dấu `'`**, vì ký tự này gây lỗi 500 ở tìm kiếm (mục 1.2).
- **Chữ đầu của loại hàng luôn viết hoa.** Các từ khóa có `expect_hit=0` nhờ sai hoa thường dựa vào điều này.

`POST /api/products` không yêu cầu token, nên script nạp được mà không cần đăng nhập admin. Việc một endpoint ghi dữ liệu không có xác thực là một lỗi của SUT, ghi nhận để báo ở bước tổng hợp lỗi.

### 2.3 Cấu trúc CSV

Cả bốn file là UTF-8, có một dòng tiêu đề, phân cách bằng dấu phẩy.

| File | Cột | Số dòng dữ liệu |
|---|---|---|
| `users.csv` | `email,password` | 1000 |
| `lockout_users.csv` | `email,wrong_password` | 20 |
| `search.csv` | `keyword,expect_hit` | 23 |
| `orders.csv` | `product_id,quantity,shipping_address` | 97 |

- **Không giá trị nào chứa dấu phẩy, nháy kép, nháy đơn hay gạch chéo ngược.** Nhờ đó JMeter không cần bật chế độ quoted data, và giá trị chèn thẳng vào body JSON không làm hỏng cú pháp. Địa chỉ dùng ` - ` thay cho dấu phẩy.
- **`expect_hit` (1 hoặc 0)** cho biết từ khóa phải có kết quả hay không. Từ khóa không khớp vẫn trả 200 với `[]` (mục 4.1), nên chỉ kiểm mã 200 thì không biết tìm kiếm có trả dữ liệu hay không.
- **`orders.csv` không có `name`, `price`, `total_amount`.** Các giá trị này lấy từ response xem chi tiết lúc chạy (mục 4.1).
- **23 và 97 không có ước chung**, nên tổ hợp từ khóa với đơn hàng chỉ lặp lại sau 2231 vòng, không theo chu kỳ ngắn.
- **`orders.csv` rải trên toàn bộ 205 sản phẩm:** dòng thứ i lấy sản phẩm ở vị trí `i × 19 mod 205`. Vì 19 và 205 không có ước chung, 97 dòng là 97 sản phẩm khác nhau, gồm cả id chẵn lẫn id lẻ. Id chẵn trả `price` kiểu chuỗi, id lẻ trả kiểu số (mục 1.3), nên test plan phải xử lý được cả hai.

### 2.4 Từ khóa tìm kiếm

| Nhóm | Từ khóa | `expect_hit` | Phát hiện liên quan |
|---|---|---|---|
| Không dấu, nhiều kết quả | `Samsung`, `Dell`, `Logitech`, `Sony`, `Pro`, `Laptop` | 1 | Tải đọc thông thường |
| Không dấu, khác hoa thường | `iphone`, `macbook`, `SAMSUNG`, `tai nghe` | 1 | Không phân biệt hoa thường với ASCII |
| Có dấu, đúng hoa thường, có dấu cách | `Bàn phím`, `Điện thoại`, `Chuột không dây`, `phím cơ` | 1 | Phải mã hóa URL, nếu không nhận 400 |
| Hẹp | `Galaxy S24`, `Keychron Q1`, `iPhone 15`, `Inspiron` | 1 | Tập kết quả nhỏ |
| Không có sản phẩm nào | `khongcosanpham`, `xyz123`, `máy giặt` | 0 | Trả 200 với `[]` |
| Có dấu, sai hoa thường | `BÀN PHÍM`, `điện thoại` | 0 | Có phân biệt hoa thường với chữ có dấu |

5 trong 23 từ khóa (khoảng 22%) không có kết quả. Không có từ khóa chứa `'` hay `%`: lỗi 500 do `'` là lỗi chức năng đã ghi nhận, đưa vào sẽ làm bẩn tỉ lệ lỗi của bài test tải.

### 2.5 Giới hạn đã chấp nhận

- **Từ khóa tìm kiếm và sản phẩm được xem không liên quan nhau.** Id để xem chi tiết lấy từ `orders.csv`, không lấy từ kết quả tìm kiếm. Người dùng thật thường xem một sản phẩm trong kết quả vừa tìm. Đổi lại, cách này giữ được nhóm từ khóa không có kết quả mà không làm đứt workflow, và cho phép assertion ở bước xem chi tiết so đúng id đã gửi.
- **Danh mục 205 sản phẩm vẫn nhỏ.** Nó đủ để tìm kiếm trả về tập kết quả có kích thước khác nhau (từ 0 tới 26 dòng), nhưng không đại diện cho một danh mục hàng chục nghìn sản phẩm.
- **Tên, giá, mô tả sản phẩm là dữ liệu tự tạo**, không phải giá thị trường.

## 3. Script

### 3.1 `scripts/sut.sh`

| Lệnh | Hành vi |
|---|---|
| `start` | Bật `node server.js` trong thư mục backend, ghi PID, chờ tới khi sẵn sàng |
| `stop` | Dừng đúng tiến trình do `start` bật |
| `reset` | `stop` rồi `start`. Backend nạp lại seed mỗi lần bật (mục 3.2) nên DB về trạng thái gốc |
| `status` | PID, cổng, RSS, số sản phẩm trong DB |

- **Vị trí SUT:** biến `SUT_DIR`, mặc định `../../eshop-sut-main` tính từ gốc repo.
- **"Sẵn sàng" nghĩa là seed đã nạp xong:** có đúng 5 sản phẩm và admin đăng nhập được. Chỉ chờ cổng mở là chưa đủ, vì backend mở cổng trong khi `database.js` còn đang tạo bảng.
- **`stop` không dừng nhầm tiến trình khác:** trước khi dừng, script kiểm tra PID đã lưu còn đúng là tiến trình chạy trong thư mục backend của SUT. Script không dùng `killall node`.
- **Không bật đè:** nếu cổng 3000 đang bị tiến trình khác dùng, `start` và `reset` báo lỗi và dừng.

### 3.2 `scripts/seed.py N`

Viết bằng Python, chỉ dùng thư viện chuẩn. Trình tự:

1. Kiểm tra backend đang chạy và đang ở trạng thái gốc.
2. Đăng ký N tài khoản luồng chính.
3. Đăng ký 20 tài khoản nhánh đăng nhập sai (đổi bằng `--lockout`).
4. Nạp 200 sản phẩm, thu id từ response.
5. Ghi `users.csv`, `lockout_users.csv`, `orders.csv`. Không đụng tới `search.csv`.

Mọi lệnh gọi đều được kiểm kết quả; gặp response ngoài mong đợi thì script dừng ngay.

| Mã thoát | Ý nghĩa |
|---|---|
| 0 | Thành công |
| 2 | Backend không phản hồi |
| 3 | Backend không ở trạng thái gốc: đã có tài khoản `hw05_*` hoặc số sản phẩm khác 5 |
| 4 | Một lệnh gọi API trả kết quả ngoài mong đợi |

Mã 3 là cơ chế chặn chạy lần hai khi chưa reset. Nó cần thiết vì `POST /api/register` không chặn trùng email (mục 3.2): seed hai lần sẽ tạo 2000 bản ghi cho 1000 email.

## 4. Kiểm chứng

Mọi output dưới đây chép từ [`chay_kiem_chung.log`](../evidence/du_lieu/chay_kiem_chung.log), chạy lúc 13:11–13:13 ngày 30/11/2026.

### 4.1 Reset rồi seed

```
$ scripts/sut.sh reset
backend: không chạy
backend: đã bật, PID 177708, cổng 3000, log /tmp/eshop-sut-hw05-1000/backend.log
reset: dữ liệu đã về seed (2 user, 5 sản phẩm, 0 đơn hàng)
[exit 0]

$ python3 scripts/seed.py 1000
đã đăng ký 1000 tài khoản luồng chính
đã đăng ký 20 tài khoản nhánh đăng nhập sai
đã nạp 200 sản phẩm, id 6..205
  ghi data/users.csv: 1000 dòng dữ liệu
  ghi data/lockout_users.csv: 20 dòng dữ liệu
  ghi data/orders.csv: 97 dòng dữ liệu
xong. data/search.csv là file viết tay, không bị thay đổi.
[exit 0]

$ scripts/sut.sh status
backend: chạy, PID 177708, cổng 3000, RSS 102672 kB
sản phẩm trong DB: 205
[exit 0]
```

### 4.2 Bốn điều cần chứng minh

`scripts/verify_data.py` gọi thật tới backend cho từng dòng của từng CSV:

```
$ python3 scripts/verify_data.py
Số dòng dữ liệu: users.csv 1000, lockout_users.csv 20, orders.csv 97, search.csv 23

Trong DB: 1022 user, 205 sản phẩm

[ĐẠT] K1: đăng nhập 1000 dòng của users.csv: mã trả về {200: 1000}, 1000 dòng có token và đúng email
[ĐẠT] K2: 1020 email trong hai CSV, 1020 email khác nhau; email trùng trong DB: 0; email CSV không có đúng 1 bản ghi trong DB: 0
[ĐẠT] K3: 20 tài khoản nhánh đăng nhập sai: 20 tồn tại và chưa bị khóa; trùng với luồng chính: 0
[ĐẠT] K4: 97 product_id của orders.csv (97 id khác nhau, từ 1 tới 203): 97 id trả đúng sản phẩm; {'lẻ': 49, 'chẵn': 48}; kiểu của price: {'int': 49, 'str': 48}
[ĐẠT] K4b: quantity là số nguyên dương: {'1': 33, '2': 32, '3': 32}; 20 địa chỉ khác nhau, không địa chỉ nào rỗng

  từ khóa               expect_hit  mã   số kết quả
  Samsung               1           200  26
  Dell                  1           200  15
  Logitech              1           200  10
  Sony                  1           200  5
  Pro                   1           200  18
  Laptop                1           200  25
  iphone                1           200  6
  macbook               1           200  1
  SAMSUNG               1           200  26
  tai nghe              1           200  26
  Bàn phím              1           200  26
  Điện thoại            1           200  25
  Chuột không dây       1           200  25
  phím cơ               1           200  26
  Galaxy S24            1           200  2
  Keychron Q1           1           200  1
  iPhone 15             1           200  3
  Inspiron              1           200  2
  khongcosanpham        0           200  0
  xyz123                0           200  0
  máy giặt              0           200  0
  BÀN PHÍM              0           200  0
  điện thoại            0           200  0

[ĐẠT] K5: 23 từ khóa: 23 trả mã 200 và khớp expect_hit
[ĐẠT] K6: không giá trị nào chứa dấu phẩy, nháy kép, nháy đơn, gạch chéo ngược hay khoảng trắng thừa ở đầu cuối

KẾT QUẢ: mọi phép kiểm đều đạt
[exit 0]
```

| Yêu cầu | Phép kiểm | Cách kiểm | Kết quả |
|---|---|---|---|
| Mọi dòng trong CSV tài khoản đăng nhập được | K1 | `POST /api/login` cho từng dòng; đạt khi mã 200, có `token`, và `user.email` trong response đúng bằng email đã gửi | 1000/1000 |
| Không email nào trùng | K2 | Đếm trong hai CSV gộp lại; đối chiếu với `GET /api/admin/users`: mỗi email phải có đúng một bản ghi | 1020 email khác nhau, 0 trùng trong DB |
| Mọi `product_id` tồn tại | K4 | `GET /api/products/:id` cho từng dòng; đạt khi `id` trong body đúng bằng id đã gửi | 97/97 |
| Mọi từ khóa trả mã 200 | K5 | `GET /api/products?search=` (có mã hóa URL) cho từng từ khóa; đạt khi mã 200 **và** có/không có kết quả đúng như `expect_hit` | 23/23 |

Ba điểm về cách kiểm:

- **K4 không dựa vào mã trạng thái.** Id không tồn tại vẫn trả 200 với `{}` (mục 1.3), nên phép kiểm so `id` trong body.
- **K5 so số kết quả thật với `expect_hit`.** Giá trị 0/1 phụ thuộc vào 200 tên sản phẩm do script sinh, nên phải kiểm trên DB đã seed. Ví dụ `điện thoại` cho 0 kết quả trong khi `Điện thoại` cho 25, đúng như hành vi phân biệt hoa thường với chữ có dấu.
- **K3 không thử đăng nhập với tài khoản nhánh đăng nhập sai.** Một lần đăng nhập sai sẽ làm bộ đếm tăng 2 và để lại trạng thái trước khi test bắt đầu. Sự tồn tại và trạng thái chưa khóa của 20 tài khoản này được kiểm qua danh sách của admin. Việc `wrong_password` thật sự bị từ chối sẽ thấy ở lần chạy thử test plan đầu tiên; ở bước này điều đó **chưa được kiểm chứng bằng lệnh gọi**, chỉ đảm bảo bằng việc `seed.py` đăng ký các tài khoản này với một mật khẩu khác.

### 4.3 Script kiểm chứng có bắt được dữ liệu sai không

Một script chỉ in ra "ĐẠT" thì chưa nói lên gì nếu nó không thể in ra "KHÔNG ĐẠT". Thêm ba dòng sai vào CSV rồi chạy lại:

```
$ echo '9999,1,Dia chi sai' >> data/orders.csv; echo 'Samsung,0' >> data/search.csv; echo 'hw05_user0001@test.local,MatKhauKhac1' >> data/users.csv

$ python3 scripts/verify_data.py | grep -E '^\[|^ {9}|SAI|KẾT QUẢ'
[KHÔNG ĐẠT] K1: đăng nhập 1001 dòng của users.csv: mã trả về {200: 1000, 401: 1}, 1000 dòng có token và đúng email
         hw05_user0001@test.local: HTTP 401
[KHÔNG ĐẠT] K2: 1021 email trong hai CSV, 1020 email khác nhau; email trùng trong DB: 0; email CSV không có đúng 1 bản ghi trong DB: 0
         hw05_user0001@test.local
[ĐẠT] K3: 20 tài khoản nhánh đăng nhập sai: 20 tồn tại và chưa bị khóa; trùng với luồng chính: 0
[KHÔNG ĐẠT] K4: 98 product_id của orders.csv (98 id khác nhau, từ 1 tới 9999): 97 id trả đúng sản phẩm; ...
         product_id 9999: HTTP 200, body {}
  Samsung               0           200  26   <-- SAI
[KHÔNG ĐẠT] K5: 24 từ khóa: 23 trả mã 200 và khớp expect_hit
         Samsung: HTTP 200, 26 kết quả, expect_hit=0
KẾT QUẢ: KHÔNG ĐẠT (K1, K2, K4, K5)
```

Cả ba dòng sai đều bị bắt, kể cả `product_id 9999` vốn trả mã 200. Sau đó ba file được khôi phục bằng `git checkout -- data/` và script lại báo mọi phép kiểm đều đạt.

Trong log, dòng `[exit 0]` ngay sau lệnh này là mã thoát của `grep`, không phải của `verify_data.py`. Lần đăng nhập sai duy nhất trong phép đối chứng làm bộ đếm của `hw05_user0001` lên 2; lần đăng nhập đúng kế tiếp đưa nó về 0, và backend được reset ngay sau đó.

### 4.4 Chạy lần hai khi chưa reset

```
products: 205
users: 1022

$ python3 scripts/seed.py 1000
LỖI: backend không ở trạng thái gốc, không seed.
  tài khoản hw05_* đã có: 1020
  số sản phẩm: 205 (trạng thái gốc là 5)
Đăng ký không chặn trùng email nên seed lần hai sẽ tạo bản ghi trùng.
Chạy scripts/sut.sh reset rồi seed lại.
[exit 3]

products: 205
users: 1022
```

Script từ chối, thoát với mã 3, và số bản ghi trong DB không đổi. Khi backend tắt, script thoát với mã 2:

```
$ python3 scripts/seed.py 1000
LỖI: backend không phản hồi tại http://localhost:3000 (<urlopen error [Errno 111] Connection refused>). Chạy scripts/sut.sh start trước.
[exit 2]
```

### 4.5 Seed cho kết quả lặp lại được

Sau lượt seed thứ nhất, bốn file CSV được đưa vào index của git (`git add data/`). Sau đó reset và seed lại từ đầu:

```
$ sha256sum data/*.csv            # sau lượt 1
0db18bd691a621b492e3ff8c1568824214cef5a7ffb07aa13d23d3cede44968c  data/lockout_users.csv
56d485f416473acd57e3fcdfb15d5013668848a0cbeedbd6259dd41db9a70815  data/orders.csv
43ab73cf8732fdf6d5c40db6e8f103e0454956aeb23dbccb68818eabc96643b3  data/search.csv
c96be5b53354da7e4604ae54798c8d9489109f11aa375162cd47035215c32e14  data/users.csv

$ scripts/sut.sh reset
$ python3 scripts/seed.py 1000
đã nạp 200 sản phẩm, id 6..205

$ sha256sum data/*.csv | diff - <sha256 của lượt 1> && echo 'sha256 giống hệt lượt 1'
sha256 giống hệt lượt 1

$ git diff --stat -- data/ | wc -l; git diff --quiet -- data/ && echo 'git diff rỗng: ...'
0
git diff rỗng: CSV sau lượt 2 giống hệt bản đã stage ở lượt 1
```

Lượt seed thứ ba (dùng để đo thời gian) cũng cho `git diff` rỗng. Sau lượt 2, `verify_data.py` chạy lại và mọi phép kiểm đều đạt, tức là các CSV giống hệt đó vẫn khớp với DB vừa được dựng lại.

Hệ quả: file CSV đã commit dùng được sau bất kỳ lần `reset` rồi `seed.py 1000` nào, không cần commit lại. Điều này chỉ đúng khi N không đổi và danh mục trong `seed.py` không bị sửa.

## 5. Trạng thái sau bước này

Backend đã được tắt:

```
$ scripts/sut.sh stop; scripts/sut.sh status
backend: đã dừng (PID 178711)
backend: không chạy
```

Dữ liệu test không tồn tại giữa các lần bật backend. Trước mỗi lần chạy test phải chạy lại `reset` rồi `seed.py`.
