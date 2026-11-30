# Workflow JMeter và baseline

Bước này dựng workflow trong JMeter và chạy baseline với 1 người dùng ảo. Chưa có ba kịch bản Load, Stress, Spike.

- **Công cụ:** Apache JMeter 5.6.3, chỉ dùng thành phần gốc, không plugin.
- **Căn cứ thiết kế:** [khảo sát endpoint](01_khao_sat_endpoint.md) và [dữ liệu test](02_du_lieu_test.md).
- **Kết quả:** baseline 20 vòng cho 0 lỗi; 20 đơn hàng trong DB khớp từng dòng CSV.

## 1. File

| File | Vai trò |
|---|---|
| [`test-plans/fragment_workflow.jmx`](../test-plans/fragment_workflow.jmx) | Workflow 5 bước, dùng chung |
| [`test-plans/fragment_lockout.jmx`](../test-plans/fragment_lockout.jmx) | Nhánh đăng nhập sai, dùng chung |
| [`test-plans/23120031_Baseline_20261130.jmx`](../test-plans/23120031_Baseline_20261130.jmx) | Plan baseline |
| [`results/23120031_Baseline_20261130.jtl`](../results/23120031_Baseline_20261130.jtl) | Log thô của lượt chạy chính thức |
| [`reports/23120031_Baseline_20261130/`](../reports/23120031_Baseline_20261130/index.html) | HTML report |
| [`scripts/verify_baseline.py`](../scripts/verify_baseline.py) | Đối chiếu `.jtl` với dữ liệu trong backend |
| [`evidence/baseline/chay_baseline.log`](../evidence/baseline/chay_baseline.log) | Toàn bộ lệnh và output của các lượt chạy trong báo cáo này |

## 2. Cấu trúc test plan

### 2.1 Workflow dùng lại bằng Include Controller

Ba kịch bản sau này là ba file `.jmx` riêng. Module Controller chỉ gọi được thành phần trong cùng một file, nên workflow được đặt ở file ngoài và nạp bằng Include Controller, một thành phần gốc của JMeter.

```
fragment_workflow.jmx
└─ Test Fragment "Workflow"
   ├─ HTTP Request Defaults        host, port, timeout, UTF-8
   ├─ HTTP Header Manager          Content-Type: application/json
   ├─ CSV Data Set  users.csv      email, password
   ├─ CSV Data Set  search.csv     keyword, expect_hit
   ├─ CSV Data Set  orders.csv     product_id, quantity, shipping_address
   ├─ Uniform Random Timer         think-time, chạy trước mỗi request
   ├─ Response Assertion           mã trạng thái 200, áp dụng cho cả 5 request
   ├─ Result Status Action Handler lỗi → Start Next Thread Loop
   ├─ 01 POST /api/login
   ├─ 02 GET /api/products?search=
   ├─ 03 GET /api/products/{id}
   ├─ 04 POST /api/cart            + Header Authorization: Bearer ${token}
   └─ 05 POST /api/checkout        + Header Authorization: Bearer ${token}

fragment_lockout.jmx
└─ Test Fragment "Lockout"
   ├─ HTTP Request Defaults, Header Manager, Timer (như trên)
   ├─ CSV Data Set  lockout_users.csv   lock_email, wrong_password
   └─ 01x POST /api/login (sai mật khẩu)

23120031_Baseline_20261130.jmx
├─ Thread Group "Luồng chính"     1 thread × 20 vòng → Include fragment_workflow.jmx
├─ Thread Group "Đăng nhập sai"   1 thread × 60 vòng → Include fragment_lockout.jmx
└─ View Results Tree              chỉ để debug baseline
```

- **Mọi cấu hình của workflow nằm trong file fragment:** địa chỉ máy chủ, CSV, think-time, assertion và cách xử lý lỗi. Một test plan gọi nó chỉ khai báo Thread Group và listener, nên ba kịch bản không thể khác nhau ở những chỗ đó.
- **CSV ở chế độ "All threads"** chia sẻ con trỏ theo tên file. Khi một kịch bản nạp cùng fragment vào nhiều Thread Group, các nhóm vẫn rút tài khoản từ một hàng chung và không trùng nhau.
- **Phụ thuộc:** một file kịch bản không chạy được nếu thiếu hai file fragment cùng thư mục.
- **Mỗi Thread Group tắt "Same user on each iteration"**, để mỗi vòng là một người dùng mới với kết nối mới.

### 2.2 Tham số điều chỉnh qua property

Mọi giá trị có mặc định; chỉ cần `-J` khi muốn đổi.

| Property | Mặc định | Ý nghĩa |
|---|---|---|
| `host`, `port` | `localhost`, `3000` | Địa chỉ backend |
| `thinkMin`, `thinkRange` | `1000`, `2000` | Think-time: tối thiểu và khoảng ngẫu nhiên (ms) |
| `usersCsv`, `searchCsv`, `ordersCsv`, `lockoutCsv` | `../data/<tên>.csv` | Đường dẫn CSV, tính từ thư mục chứa file `.jmx` |
| `loops`, `lockoutLoops` | `20`, `60` | Số vòng của hai Thread Group (chỉ ở plan baseline) |

## 3. Trích và truyền giá trị

| Bước | Lấy từ CSV | Trích từ response | Dùng ở |
|---|---|---|---|
| 01 login | `email`, `password` | `token` ← `$.token` | Header `Authorization` của 04 và 05 |
| 02 search | `keyword` (bật URL Encode) | – | – |
| 03 detail | `product_id` | `p_id`, `p_name`, `p_price` ← `$.id`, `$.name`, `$.price` | Body của 04 |
| 04 cart | `quantity` | – | – |
| 05 checkout | `shipping_address` | `order_id` ← `$.orderId` | Chỉ để truy vết |

- **Thành phần trích:** JSON Extractor. Mọi biến có giá trị mặc định `NOT_FOUND`, để một lần trích hỏng không âm thầm dùng lại giá trị của vòng trước.
- **`total_amount`** được tính ngay sau bước 03, trong một JSR223 Assertion (Groovy, bật cache): `price × quantity`.
- **Kiểu của `price`:** id chẵn trả chuỗi (`"28000000"`), id lẻ trả số ([khảo sát mục 1.3](01_khao_sat_endpoint.md)). JSON Extractor đưa cả hai về cùng một chuỗi chữ số, nên body bước 04 luôn gửi `price` dạng số.

Body gửi đi:

```
04:  {"id":${p_id},"name":"${p_name}","price":${p_price},"quantity":${quantity}}
05:  {"total_amount":${total_amount},"shipping_address":"${shipping_address}"}
```

Tham số `search` được mã hóa URL. Ví dụ lấy từ cột `URL` của `.jtl`:

```
http://localhost:3000/api/products?search=B%C3%A0n+ph%C3%ADm
http://localhost:3000/api/products?search=%C4%90i%E1%BB%87n+tho%E1%BA%A1i
```

## 4. Assertion

| Bước | Thành phần | Điều kiện đạt | Phát hiện nó xử lý |
|---|---|---|---|
| 01–05 | Response Assertion (mức fragment) | Mã trạng thái là 200 | – |
| 01 | Response Assertion, Contains | Body có `"token":"<ba đoạn ngăn bởi dấu chấm>"` | Các bước sau phụ thuộc token |
| 01 | Response Assertion, Substring | Body có `"email":"${email}"` | Token phải thuộc đúng tài khoản đã gửi |
| 02 | JSR223 Assertion (Groovy, bật cache) | Body là mảng JSON; khác rỗng khi `expect_hit=1`, rỗng khi `expect_hit=0` | Không khớp vẫn trả 200 với `[]` |
| 03 | Response Assertion, Substring | Body bắt đầu bằng `{"id":${product_id},"name":"` | Id sai vẫn trả 200 với `{}` |
| 03 | JSR223 Assertion (Groovy, bật cache) | `p_price` và `quantity` là số nguyên | Kiểu của `price` không ổn định |
| 04 | Response Assertion, Substring | Body là `{"message":"Added to cart"}` | – |
| 05 | Response Assertion, Contains | Body có `"orderId":<số>` | – |
| 01x | Response Assertion, Matches, **Ignore Status** | Mã trạng thái là 401 hoặc 403 | Kết quả mong đợi không bị tính là lỗi |
| 01x | Response Assertion, Substring | Body bắt đầu bằng `{"error":"` | – |

Về hai JSR223 Assertion:

- **Ngôn ngữ Groovy, bật "Cache compiled script if available".**
- **Không dùng `${...}` trong script;** biến được đọc bằng `vars.get(...)`. Nếu dùng `${...}`, JMeter thay giá trị vào mã nguồn trước khi biên dịch, mỗi vòng thành một script khác nhau và cache mất tác dụng.
- **Assertion bước 02 không parse cả body.** Nó chỉ kiểm body mở đầu bằng `[`, kết thúc bằng `]`, và có đúng bằng `[]` hay không. Body tìm kiếm có thể dài vài nghìn byte; parse đầy đủ ở mỗi request sẽ tốn CPU của máy sinh tải mà không thêm thông tin cần thiết.

**Assertion của bước 04 và 05 không phát hiện được body gửi sai**, vì backend nhận mọi body và trả cùng một thông báo ([khảo sát mục 1.4, 1.5](01_khao_sat_endpoint.md)). Điểm này được bù bằng việc đối chiếu giỏ hàng và đơn hàng trong backend ở mục 7.

**Lỗi ở một bước thì bỏ phần còn lại của vòng đó.** Một nguyên nhân chỉ được đếm thành một lỗi: login hỏng không kéo theo lỗi 401 ở bước 04 và 05. Hệ quả khi đọc kết quả: lúc có lỗi, các bước sau có ít mẫu hơn các bước trước, nên **tỉ lệ lỗi phải tính theo từng bước, với mẫu số là số mẫu của chính bước đó**.

## 5. Think-time

Uniform Random Timer 1–3 giây, đặt ở mức fragment nên chạy trước cả năm request.

- **Có quãng nghỉ trước login.** Vì lỗi làm vòng lặp bắt đầu lại, nếu không nghỉ trước login thì khi backend trả lỗi nhanh, các thread sẽ quay vòng ở tốc độ tối đa và tự tạo ra tải ngoài thiết kế.
- **Một vòng có năm quãng nghỉ**, trung bình khoảng 10 giây. Mỗi người dùng ảo tạo khoảng 0,5 request/giây.
- **Cùng một giá trị cho mọi kịch bản.** Giữa Load, Stress và Spike chỉ số người dùng ảo thay đổi; nếu think-time cũng đổi thì không nói được điểm gãy do yếu tố nào.
- **Giới hạn:** 1–3 giây ngắn hơn người dùng thật, vốn thường mất hàng chục giây ở mỗi trang. Mức này được chọn để đạt tải có nghĩa với số thread JMeter chạy được trên một máy.

Think-time đo được từ `.jtl` của lượt chính thức (khoảng trống giữa lúc một mẫu kết thúc và mẫu kế tiếp bắt đầu, trên cùng một thread):

| Thread | Số quãng nghỉ | Ngắn nhất | Dài nhất | Trung bình |
|---|---|---|---|---|
| Luồng chính | 99 | 1055 ms | 2974 ms | 2070 ms |
| Đăng nhập sai | 59 | 1004 ms | 2965 ms | 2012 ms |

Cột `IdleTime` của `.jtl` luôn bằng 0 và không phản ánh think-time, nên phải tính từ `timeStamp` và `elapsed` như trên.

## 6. Chạy baseline

Từ gốc repo:

```
scripts/sut.sh reset && python3 scripts/seed.py 1000
jmeter -n -t test-plans/23120031_Baseline_20261130.jmx \
       -l results/23120031_Baseline_20261130.jtl \
       -j results/23120031_Baseline_20261130.jmeter.log \
       -e -o reports/23120031_Baseline_20261130
python3 scripts/verify_baseline.py results/23120031_Baseline_20261130.jtl
```

Lượt chính thức chạy lúc 13:35:55–13:39:24 ngày 30/11/2026:

```
summary =    160 in 00:03:28 =    0.8/s Avg:     6 Min:     3 Max:    64 Err:     0 (0.00%)
```

File log của JMeter không có dòng `ERROR` hay `WARN` nào.

## 7. Chứng minh plan đúng

Output dưới đây chép từ [`chay_baseline.log`](../evidence/baseline/chay_baseline.log).

### 7.1 Số mẫu và số lỗi từng bước trong `.jtl`

```
$ python3 scripts/verify_baseline.py results/23120031_Baseline_20261130.jtl
File: results/23120031_Baseline_20261130.jtl
Tổng số mẫu: 160; thời lượng: 205.6 giây

  nhãn                                    mẫu  lỗi  mã trả về               TB ms  min  max
  01 POST /api/login                       20    0  {'200': 20}               8.0    4   64
  02 GET /api/products?search=             20    0  {'200': 20}               4.1    3    6
  03 GET /api/products/{id}                20    0  {'200': 20}               3.5    3    5
  04 POST /api/cart                        20    0  {'200': 20}               4.0    3    9
  05 POST /api/checkout                    20    0  {'200': 20}              14.2   10   23
  01x POST /api/login (sai mật khẩu)       60    0  {'401': 40, '403': 20}    4.8    3   14

[ĐẠT] B1: mỗi bước 01-05 có đúng 20 mẫu, 0 lỗi, mã 200
[ĐẠT] B2: nhánh đăng nhập sai: 60 mẫu, 60 success=true; 40 mẫu đầu (2 lượt qua 20 tài khoản): {'401': 40}; 20 mẫu sau: {'403': 20}
```

- **Luồng chính:** mỗi bước 20 mẫu, 0 lỗi. `statistics.json` của HTML report cho cùng số mẫu, cùng số lỗi và cùng thời gian trung bình.
- **Nhánh đăng nhập sai:** 60 mẫu qua 20 tài khoản, ba lượt. Hai lượt đầu nhận 401, lượt thứ ba nhận 403, đúng với hành vi "sai lần hai là khóa" ([khảo sát mục 2](01_khao_sat_endpoint.md)). Cả 60 mẫu có `success=true`, nên không làm tăng tỉ lệ lỗi. Mẫu 403 đầu tiên xuất hiện ở giây 80 và mẫu cuối ở giây 119, đều trong khoảng 180 giây khóa.
- **Kết quả này cũng xác nhận điều còn bỏ ngỏ ở [báo cáo dữ liệu, mục 4.2](02_du_lieu_test.md):** `wrong_password` trong `lockout_users.csv` thật sự bị backend từ chối.

Thời gian đáp ứng ở đây là của 1 người dùng ảo trên backend rảnh. Chúng là mốc tham chiếu khi không tải, không phải kết quả test hiệu năng. Mẫu login đầu tiên mất 64 ms, các mẫu sau 4–9 ms.

### 7.2 Số đơn hàng trong DB khớp số lần checkout

```
[ĐẠT] B3: đơn hàng trong DB: 20; checkout thành công trong .jtl: 20
```

Số đơn hàng đọc từ `GET /api/admin/orders` ngay sau khi JMeter kết thúc. Backend vừa được reset trước lượt chạy nên 20 đơn này đều do lượt chạy tạo ra.

### 7.3 Nội dung đơn hàng đúng với dòng CSV

Vì chỉ có 1 thread và CSV được đọc tuần tự, vòng thứ i dùng dòng thứ i của `users.csv` và `orders.csv`. Mỗi đơn hàng trong DB vì vậy đối chiếu được với đúng một dòng CSV. Giá để tính tổng tiền mong đợi lấy từ `GET /api/products/:id`.

```
[ĐẠT] B4: 20/20 đơn hàng có user_id, shipping_address, total_amount đúng với dòng CSV tương ứng
[ĐẠT] B5: 20/20 giỏ hàng có đúng 1 dòng với id, name, price (kiểu số), quantity đúng
[ĐẠT] B6: 20/20 tài khoản nhánh đăng nhập sai đang bị khóa, login_attempts: {4: 20}; tài khoản luồng chính bị khóa hoặc có bộ đếm khác 0: 0
```

Một đơn với sản phẩm id lẻ (API trả `price` kiểu số):

```
Chi tiết vòng 7:
  users.csv  dòng 8: hw05_user0007@test.local,Hw05!Pw0007
  orders.csv dòng 8: 115,1,76 Trường Chinh - Phường Tân Hưng Thuận - Quận 12 - TP.HCM
  GET /api/products/115: name='Chuột không dây Razer Pro Click Mini', price=1250000 (kiểu int)
  mong đợi: user_id=9, total_amount=1250000 x 1 = 1250000
  đơn hàng trong DB: {"id": 7, "user_id": 9, "total_amount": 1250000, "status": "pending", "shipping_address": "76 Trường Chinh - Phường Tân Hưng Thuận - Quận 12 - TP.HCM", ..., "user_name": "HW05 User 0007"}
```

Một đơn với sản phẩm id chẵn (API trả `price` kiểu chuỗi), số lượng 2:

```
Chi tiết vòng 2:
  users.csv  dòng 3: hw05_user0002@test.local,Hw05!Pw0002
  orders.csv dòng 3: 20,2,227 Nguyễn Văn Cừ - Phường 4 - Quận 5 - TP.HCM
  GET /api/products/20: name='Điện thoại Xiaomi Poco F6', price='6300000' (kiểu str)
  mong đợi: user_id=4, total_amount=6300000 x 2 = 12600000
  đơn hàng trong DB: {"id": 2, "user_id": 4, "total_amount": 12600000, "status": "pending", "shipping_address": "227 Nguyễn Văn Cừ - Phường 4 - Quận 5 - TP.HCM", ..., "user_name": "HW05 User 0002"}
```

Địa chỉ tiếng Việt có dấu được lưu nguyên vẹn. `user_id` là 9 cho tài khoản thứ 7 vì hai tài khoản seed gốc chiếm id 1 và 2.

**B5 là phép kiểm cho body của bước 04.** Sau khi chạy, script đăng nhập lại từng tài khoản và đọc `GET /api/cart`: mỗi giỏ có đúng một dòng, với `id`, `name`, `quantity` đúng và `price` kiểu số. Đây là cách duy nhất biết body thêm giỏ đúng, vì response của bước 04 không phản ánh nội dung đã gửi.

### 7.4 Đường dẫn tương đối không phụ thuộc thư mục chạy

Include Controller và CSV Data Set đều dùng đường dẫn tương đối. Baseline được chạy lại từ thư mục `test-plans/`, sau một lần reset và seed mới:

```
$ cd test-plans && pwd && jmeter -n -t 23120031_Baseline_20261130.jmx -l ../evidence/baseline/23120031_Baseline_20261130_tu_test-plans.jtl ...
/home/npdinh/study/Homeworks/HW05/HW05_23120031/test-plans
summary =    160 in 00:03:31 =    0.8/s Avg:     6 Min:     2 Max:   118 Err:     0 (0.00%)
```

| | Chạy từ gốc repo | Chạy từ `test-plans/` |
|---|---|---|
| Tổng số mẫu | 160 | 160 |
| Mẫu và lỗi mỗi bước 01–05 | 20 mẫu, 0 lỗi | 20 mẫu, 0 lỗi |
| Nhánh đăng nhập sai | 40 × 401, 20 × 403 | 40 × 401, 20 × 403 |
| Đơn hàng trong DB | 20 | 20 |
| B1–B6 | đều đạt | đều đạt |
| Đơn của vòng 7 | `user_id` 9, 1 250 000 | `user_id` 9, 1 250 000 |

Hai lượt cho cùng kết quả chức năng. Thời gian đáp ứng khác nhau vài mili giây giữa hai lượt, là dao động bình thường giữa các lần chạy.

Cả hai lượt đều chạy trên cùng một máy và cùng một bản sao của repo. Việc clone repo sang một máy khác rồi chạy **chưa được kiểm chứng**.

### 7.5 Assertion có bắt được lỗi không

Một plan chỉ cho ra 0 lỗi thì chưa chứng minh assertion hoạt động. Baseline được chạy thêm 4 vòng với ba file CSV cố tình sai (trong [`evidence/baseline/doi_chung/`](../evidence/baseline/doi_chung/)), truyền vào qua `-JusersCsv`, `-JsearchCsv`, `-JordersCsv`:

| Vòng | Dữ liệu sai | Mong đợi |
|---|---|---|
| 1 | `product_id` 9999 (không tồn tại) | Bước 03 lỗi; bỏ 04, 05 |
| 2 | `Samsung` với `expect_hit=0` | Bước 02 lỗi; bỏ 03, 04, 05 |
| 3 | Sai mật khẩu | Bước 01 lỗi; bỏ 02–05 |
| 4 | Không sai gì | Cả 5 bước đạt |

Kết quả trong `.jtl`:

```
01 POST /api/login             200 true
02 GET /api/products?search=   200 true
03 GET /api/products/{id}      200 false  Test failed: text expected to contain /{"id":9999,"name":"/
01 POST /api/login             200 true
02 GET /api/products?search=   200 false  expect_hit=0 nhưng có kết quả (keyword=Samsung)
01 POST /api/login             401 false  Test failed: code expected to match /200/
01 POST /api/login             200 true
02 GET /api/products?search=   200 true
03 GET /api/products/{id}      200 true
04 POST /api/cart              200 true
05 POST /api/checkout          200 true
```

- **Cả ba lỗi đều bị bắt**, kể cả hai trường hợp backend trả mã 200 (vòng 1 và vòng 2). Một plan chỉ kiểm mã trạng thái sẽ báo cả hai vòng đó là thành công.
- **Vòng lặp dừng đúng chỗ:** 11 mẫu thay vì 20, không bước nào chạy sau bước lỗi.
- **DB có đúng 1 đơn hàng**, của tài khoản thứ tư với địa chỉ `Dia chi vong 4`. Ba vòng lỗi không tạo đơn nào.
- **Cột `failureMessage` cho biết nguyên nhân** của từng lỗi trên một dòng.

## 8. Những điểm bản nháp đầu làm sai

Bản plan đầu tiên chạy thử cho 5/5 lần login thất bại. Các lỗi dưới đây được phát hiện bằng chạy thật, không phải bằng đọc lại file.

| # | Bản nháp | Hiện tượng | Nguyên nhân | Sửa |
|---|---|---|---|---|
| 1 | JSON Assertion với regex `^\Q${email}\E$` | Mọi lần login bị đánh dấu lỗi dù response đúng | Bộ regex mặc định của JMeter (ORO) không hỗ trợ cú pháp `\Q...\E` của Java | Dùng Response Assertion kiểu Substring, không cần regex |
| 2 | Nhiều JSON Assertion trên một sampler | Cột `failureMessage` của `.jtl` rỗng dù mẫu lỗi | File `.jtl` dạng CSV ghi thông báo của assertion **đầu tiên có thông báo khác null**. JSON Assertion khi đạt vẫn để lại chuỗi rỗng, che mất thông báo của assertion lỗi phía sau | Bỏ JSON Assertion, dùng Response Assertion (khi đạt không để lại thông báo) |
| 3 | Response Assertion mã trạng thái kiểu Equals | Thông báo lỗi trải trên nhiều dòng trong `.jtl` | Kiểu Equals in cả phần so sánh giá trị nhận và mong đợi | Đổi sang kiểu Matches; thông báo còn một dòng |
| 4 | Dự định đọc think-time từ cột `IdleTime` | Cột này luôn bằng 0 | `IdleTime` không ghi thời gian chờ của timer | Tính think-time từ `timeStamp` và `elapsed` |

Lỗi 2 và 3 không làm sai kết quả của baseline, nhưng sẽ gây khó khi phân tích `.jtl` của Stress, nơi cần đếm lỗi theo nguyên nhân.

Sau khi sửa lỗi 3, cả ba lượt chạy (chính thức, từ `test-plans/`, đối chứng) được chạy lại từ đầu, để mọi kết quả trong báo cáo đều sinh ra từ đúng bản plan đã commit.

So với đề xuất đã duyệt, thay đổi duy nhất là thành phần thực hiện assertion (Response Assertion thay cho JSON Assertion). Điều kiện kiểm của từng bước giữ nguyên.

## 9. Giới hạn và những điều chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Hành vi với nhiều thread | Chưa thử. Baseline chỉ có 1 thread mỗi nhóm. Việc các thread rút tài khoản không trùng nhau từ `users.csv` mới dựa trên cơ chế "All threads" của JMeter, chưa được quan sát. |
| Mở ba file `.jmx` trong giao diện JMeter | Chưa thử. Mọi lượt chạy đều ở chế độ dòng lệnh. |
| Chạy trên máy khác sau khi clone | Chưa thử (mục 7.4). |
| Assertion kiểu Substring phụ thuộc cách backend xuất JSON | Các mẫu như `{"id":20,"name":"` dựa vào việc backend xuất JSON không có khoảng trắng và giữ thứ tự trường. Nếu backend đổi cách xuất, assertion sẽ báo lỗi dù dữ liệu đúng. |
| Từ khóa và sản phẩm được xem không liên quan nhau | Giới hạn đã chấp nhận ([báo cáo dữ liệu, mục 2.5](02_du_lieu_test.md)). |
| Thời gian đáp ứng khi có tải | Chưa đo. |

## 10. Trạng thái sau bước này

Backend đã tắt. Bước dò điểm gãy chưa thực hiện.
