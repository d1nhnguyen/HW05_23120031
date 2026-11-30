# Khảo sát endpoint của workflow

Bước này chỉ khảo sát, chưa có test plan JMeter.

- **Workflow:** đăng nhập → tìm kiếm sản phẩm → xem chi tiết → thêm vào giỏ → đặt hàng.
- **Endpoint:** `POST /api/login`, `GET /api/products?search=`, `GET /api/products/:id`, `POST /api/cart`, `POST /api/checkout`.
- **SUT:** `eshop-sut-main/backend`, bật bằng `node server.js`, cổng 3000.
- **Thời điểm khảo sát:** 30/11/2026, 12:16–12:27 (giờ Việt Nam), trên máy mô tả ở [00_hardware.md](00_hardware.md).

## Cách đọc bằng chứng

Mọi kết luận dưới đây đi kèm lệnh `curl` và output thật. Output đầy đủ nằm trong ba file log:

| Log | Nội dung | Script sinh ra |
|---|---|---|
| [khao_sat_1.log](../evidence/khao_sat/khao_sat_1.log) | Lượt chính: 5 endpoint, khóa tài khoản, khởi động lại | [khao_sat_1.py](../scripts/khao_sat/khao_sat_1.py) |
| [khao_sat_2.log](../evidence/khao_sat/khao_sat_2.log) | Lượt bổ sung: body sai định dạng, mã hóa URL, đối chứng bộ nhớ, sai mật khẩu sau khi hết khóa | [khao_sat_2.py](../scripts/khao_sat/khao_sat_2.py) |
| [khao_sat_3.log](../evidence/khao_sat/khao_sat_3.log) | Gọi cart và checkout theo đúng body trong `api_specification.md` | gõ tay trong shell |

Quy ước trong các khối lệnh:

- `$B` là `http://localhost:3000`; `$TOKEN` là token của `test@eshop.com`; `$ADMIN` là token của `admin@eshop.com`.
- Dòng `[HTTP 200] [0.003s]` là mã trạng thái và thời gian của đúng lệnh đó, do `curl -w` in ra.
- Token và các response dài được rút gọn bằng `...` trong báo cáo; bản đầy đủ có trong log.
- Thời gian của một lệnh gọi đơn lẻ (2–25 ms) chỉ cho biết backend đang phản hồi, **không phải số đo hiệu năng**.

Mã nguồn backend (`server.js`, `database.js`) được đọc để giải thích nguyên nhân. Chỗ nào kết luận chỉ dựa trên mã nguồn hoặc chưa kiểm chứng được đều ghi ở [mục 6](#6-những-điều-chưa-kiểm-chứng).

---

## 1. Từng endpoint

### 1.1 `POST /api/login`

**Thành công (200).** Response có `token` và toàn bộ bản ghi `user`.

```
$ curl -s -X POST $B/api/login -H 'Content-Type: application/json' -d '{"email":"test@eshop.com","password":"Test1234!"}'
{"message":"Login successful","token":"eyJhbGciOiJIUzI1NiIs...","user":{"id":2,"name":"Test User","email":"test@eshop.com","password":"Test1234!","role":"user","login_attempts":0,"locked_until":null,"reset_token":null,"shipping_address":null,"phone":null}}
[HTTP 200] [0.007380s]
```

Phần payload của token chỉ có `id`, `role`, `iat`, không có `exp`:

```
$ echo "$TOKEN" | cut -d. -f2 | base64 -d
{"id":2,"role":"user","iat":1796015812}
```

**Các trường hợp lỗi:**

| Trường hợp | Mã | Body | Định dạng |
|---|---|---|---|
| Email không tồn tại | 401 | `{"error":"Invalid email or password"}` | JSON |
| Sai mật khẩu (chưa bị khóa) | 401 | `{"error":"Invalid email or password"}` | JSON |
| Body `{}` (thiếu email, password) | 401 | `{"error":"Invalid email or password"}` | JSON |
| Tài khoản đang bị khóa (kể cả đúng mật khẩu) | 403 | `{"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}` | JSON |
| JSON hỏng cú pháp | 400 | Trang lỗi có stack trace | HTML |
| Không gửi `Content-Type: application/json` | 500 | Trang lỗi có stack trace và đường dẫn file trên máy chủ | HTML |

```
$ curl -s -X POST $B/api/login -H 'Content-Type: application/json' -d '{"email":"khongco@eshop.com","password":"x"}'
{"error":"Invalid email or password"}
[HTTP 401] [0.003444s]

$ curl -s -o /dev/null -X POST $B/api/login -H 'Content-Type: application/json' -d '{"email":"test@eshop.com"' -w 'HTTP %{http_code}, Content-Type: %{content_type}\n'
HTTP 400, Content-Type: text/html; charset=utf-8

$ curl -s -o /dev/null -X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!' -w 'HTTP %{http_code}, Content-Type: %{content_type}\n'
HTTP 500, Content-Type: text/html; charset=utf-8

$ curl -s -X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!' | grep -o 'TypeError[^<]*<br>[^<]*' | head -1
TypeError: Cannot destructure property &#39;email&#39; of &#39;req.body&#39; as it is undefined.<br> &nbsp; &nbsp;at /home/npdinh/study/Homeworks/eshop-sut-main/backend/server.js:33:11
```

Nguyên nhân của lỗi 500: `server.js` dòng 33 lấy `email`, `password` từ `req.body` mà không kiểm tra `req.body` có tồn tại hay không.

### 1.2 `GET /api/products?search=`

Không cần token. Luôn trả một mảng JSON.

```
$ curl -s "$B/api/products?search=iPhone"
[{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"description":"Điện thoại cao cấp của Apple","imageUrl":"https://placehold.co/300x300/png?text=iPhone+15","category_id":1}]
[HTTP 200] [0.002637s]

$ curl -s "$B/api/products?search=khongcosanpham"
[]
[HTTP 200] [0.002691s]
```

| Từ khóa | Mã | Kết quả |
|---|---|---|
| `iPhone` | 200 | 1 sản phẩm |
| `iphone` (chữ thường, không dấu) | 200 | 1 sản phẩm: không phân biệt hoa thường với ký tự ASCII |
| `Pro` | 200 | 3 sản phẩm (id 1, 3, 4) |
| `khongcosanpham` | 200 | `[]` |
| rỗng (`search=`) | 200 | cả 5 sản phẩm |
| `%` | 200 | cả 5 sản phẩm (ký tự đại diện của `LIKE`) |
| `Bàn phím`, `bàn phím`, `BàN PHíM`, `phím cơ` (có mã hóa URL) | 200 | 1 sản phẩm (id 5) |
| `BÀN PHÍM` (có mã hóa URL) | 200 | `[]`: **có** phân biệt hoa thường với chữ có dấu |
| `cao cấp`, `Điện` (chỉ xuất hiện trong mô tả) | 200 | `[]`: chỉ tìm trong tên sản phẩm |
| `a'b` | **500** | `<h1>Database Error</h1><p>SQLITE_ERROR: near "b": syntax error</p>` (HTML) |
| `Bàn` gửi thẳng, **không** mã hóa URL | **400** | body rỗng |

```
$ curl -s -G $B/api/products --data-urlencode 'search=BÀN PHÍM'
[]
[HTTP 200] [0.003242s]

$ curl -s -G $B/api/products --data-urlencode 'search=BàN PHíM'
[{"id":5,"name":"Bàn phím cơ Keychron Q1",...}]
[HTTP 200] [0.002636s]

$ curl -s -G $B/api/products --data-urlencode "search=a'b"
<h1>Database Error</h1><p>SQLITE_ERROR: near "b": syntax error</p>
[HTTP 500] [0.002981s]

$ curl -s "$B/api/products?search=Bàn"

[HTTP 400] [0.001812s]
```

Nguyên nhân: `server.js` dòng 144 ghép thẳng từ khóa vào câu SQL (`... WHERE name LIKE '%${searchQuery}%'`), nên dấu `'` làm hỏng câu lệnh. Toán tử `LIKE` của SQLite chỉ bỏ qua hoa thường với ký tự ASCII.

Từ khóa có dấu cách mà không mã hóa (`search=Bàn phím`) bị chính `curl` từ chối trước khi gửi (exit code 3, URL sai định dạng), nên trường hợp đó không nói lên điều gì về backend.

### 1.3 `GET /api/products/:id`

Không cần token.

```
$ curl -s $B/api/products/1
{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"description":"Điện thoại cao cấp của Apple","imageUrl":"https://placehold.co/300x300/png?text=iPhone+15","category_id":1}
[HTTP 200] [0.003546s]

$ curl -s $B/api/products/2
{"id":2,"name":"Samsung Galaxy S24 Ultra","price":"28000000","description":"Màn hình hiển thị xuất sắc, camera siêu zoom","imageUrl":"https://placehold.co/300x300/png?text=Samsung+S24","category_id":1}
[HTTP 200] [0.002223s]

$ curl -s $B/api/products/999
{}
[HTTP 200] [0.002018s]
```

| Trường hợp | Mã | Body |
|---|---|---|
| id tồn tại, lẻ (1) | 200 | đối tượng sản phẩm, `price` là **số** |
| id tồn tại, chẵn (2) | 200 | đối tượng sản phẩm, `price` là **chuỗi** (`"28000000"`) |
| id không tồn tại (999) | **200** | `{}` |
| id không phải số (`abc`) | **200** | `{}` |
| id = 0 | **200** | `{}` |

Endpoint này **không có mã lỗi nào** trong các trường hợp đã thử: không tìm thấy vẫn trả 200. Nguyên nhân: `server.js` dòng 161 trả `status(200).json({})` khi không có bản ghi, và dòng 162 đổi `price` sang chuỗi khi id chẵn.

### 1.4 `POST /api/cart`

Cần header `Authorization: Bearer <token>`. Body theo `api_specification.md`:

```
$ curl -s -X POST $B/api/cart -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN" -d '{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":2}'
{"message":"Added to cart"}
[HTTP 200] [0.007008s]

$ curl -s $B/api/cart -H "Authorization: Bearer $TOKEN"
[{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":2}]
[HTTP 200]
```

| Trường hợp | Mã | Body |
|---|---|---|
| Token hợp lệ, body đúng mẫu | 200 | `{"message":"Added to cart"}` |
| Không có header `Authorization` | 401 | `{"error":"Unauthorized"}` |
| Header thiếu tiền tố `Bearer` | 401 | `{"error":"Unauthorized"}` |
| Token sai (`abc.def.ghi`) | 403 | `{"error":"Forbidden"}` |
| Sản phẩm không tồn tại, số lượng âm (`{"product_id":999,"quantity":-5}`) | **200** | `{"message":"Added to cart"}` |
| Body `{}` | **200** | `{"message":"Added to cart"}` |
| Body bất kỳ (`{"bat_ky":"gi cung duoc"}`) | **200** | `{"message":"Added to cart"}` |

Backend không kiểm tra nội dung body: mọi thứ gửi lên đều được thêm nguyên vẹn vào giỏ. Thêm cùng một sản phẩm hai lần tạo ra hai dòng, không cộng dồn số lượng:

```
$ curl -s $B/api/cart -H "Authorization: Bearer $TOKEN"
[{"product_id":1,"quantity":1},{"product_id":1,"quantity":1},{"product_id":999,"quantity":-5},{},{"bat_ky":"gi cung duoc"}]
[HTTP 200] [0.002324s]
```

Nguyên nhân: `server.js` dòng 290–295 chỉ làm `userCarts[userId].push(req.body)`, với `userCarts` là một biến trong bộ nhớ của tiến trình.

### 1.5 `POST /api/checkout`

Cần header `Authorization: Bearer <token>`.

```
$ curl -s -X POST $B/api/checkout -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN" -d '{"total_amount":60000000,"shipping_address":"123 Le Loi, TP.HCM"}'
{"message":"Checkout successful","orderId":1}
[HTTP 200] [0.009195s]
```

| Trường hợp | Mã | Body |
|---|---|---|
| Token hợp lệ, body đúng mẫu | 200 | `{"message":"Checkout successful","orderId":<n>}` |
| Không có header `Authorization` | 401 | `{"error":"Unauthorized"}` |
| Token sai | 403 | `{"error":"Forbidden"}` |
| `total_amount` là 1 trong khi giỏ có hàng 30 triệu | **200** | đơn được tạo với `total_amount: 1` |
| Body `{}` | **200** | đơn được tạo với `total_amount: null`, `shipping_address: null` |
| `total_amount` là chuỗi `"abc"`, địa chỉ rỗng | **200** | đơn được tạo với `total_amount: "abc"` |
| Giỏ hàng trống (tài khoản mới, chưa thêm gì) | **200** | đơn vẫn được tạo |

Các đơn "sai" đều được ghi vào DB:

```
$ curl -s $B/api/admin/orders -H "Authorization: Bearer $ADMIN"
[{"id":5,"user_id":3,"total_amount":5000,"status":"pending","shipping_address":"x",...,"user_name":"KS Empty"},
 {"id":4,"user_id":2,"total_amount":"abc","status":"pending","shipping_address":"",...},
 {"id":3,"user_id":2,"total_amount":null,"status":"pending","shipping_address":null,...},
 {"id":2,"user_id":2,"total_amount":1,...},{"id":1,"user_id":2,"total_amount":30000000,...}]
[HTTP 200] [0.003939s]
```

Giỏ hàng **không bị xóa** sau khi checkout:

```
# Giỏ hàng sau 4 lần checkout:
$ curl -s $B/api/cart -H "Authorization: Bearer $TOKEN"
[{"product_id":1,"quantity":1},{"product_id":1,"quantity":1},{"product_id":999,"quantity":-5},{},{"bat_ky":"gi cung duoc"}]
[HTTP 200] [0.001983s]
```

Nguyên nhân: `server.js` dòng 297–309 chỉ chèn một dòng vào bảng `orders` với hai giá trị client gửi lên, không đọc giỏ và không xóa giỏ. Trong các lệnh đã thử, không tìm được cách nào khiến endpoint này trả lỗi khi token hợp lệ.

---

## 2. Hành vi khóa tài khoản

Thử trên các tài khoản tạo riêng (`ks_lock1`, `ks_lock2`, `ks_lock3`), không dùng tài khoản seed. Bộ đếm và thời điểm hết khóa đọc qua `GET /api/admin/users`.

### 2.1 Diễn biến thực tế

```
ks_lock1@test.local login_attempts= 0 locked_until= None          ← mới đăng ký

# sai lần 1
{"error":"Invalid email or password"}                             [HTTP 401]
ks_lock1@test.local login_attempts= 2 locked_until= None

# sai lần 2
{"error":"Invalid email or password"}                             [HTTP 401]
ks_lock1@test.local login_attempts= 4 locked_until= 2026-11-30T05:19:53.471Z
now(UTC)= 2026-11-30T05:16:53Z

# đăng nhập ĐÚNG mật khẩu ngay sau đó
{"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}           [HTTP 403]

# sai lần 3 (trong lúc đang khóa)
{"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}           [HTTP 403]
ks_lock1@test.local login_attempts= 4 locked_until= 2026-11-30T05:19:53.471Z
```

Đăng nhập đúng mật khẩu ở các mốc thời gian sau lần sai thứ hai:

| Thời điểm | Mã | Body |
|---|---|---|
| 43 giây | 403 | Tài khoản đã bị khóa |
| 60 giây | 403 | Tài khoản đã bị khóa |
| 170 giây | 403 | Tài khoản đã bị khóa |
| 185 giây | 200 | `Login successful`; sau đó `login_attempts= 0 locked_until= None` |

Sai một lần rồi đăng nhập đúng (`ks_lock2`): bộ đếm lên 2, đăng nhập đúng trả 200 và bộ đếm về 0.

Sai thêm một lần **sau khi hết khóa** (`ks_lock3`, 185 giây sau khi bị khóa):

```
{"error":"Invalid email or password"}                             [HTTP 401]
ks_lock3@test.local login_attempts= 6 locked_until= 2026-11-30T05:29:29.328Z
now(UTC)= 2026-11-30T05:26:29Z

# đăng nhập đúng ngay sau đó
{"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}           [HTTP 403]
```

### 2.2 Trả lời ba câu hỏi

- **Sai mấy lần thì khóa?** Hai lần. Lần sai thứ hai vẫn nhận 401, và từ request kế tiếp trở đi tài khoản bị khóa.
- **Khóa bao lâu?** 180 giây. `locked_until` được đặt đúng bằng thời điểm sai cộng 180 giây (05:16:53 → 05:19:53); ở giây 170 vẫn bị khóa, ở giây 185 đã đăng nhập được.
- **Đang khóa thì đăng nhập đúng có được không?** Không, nhận 403.

Ba hành vi phụ quan sát được:

- Request gửi trong lúc đang khóa không làm đổi bộ đếm và không kéo dài thời gian khóa.
- Hết thời gian khóa thì bộ đếm **không tự về 0** (vẫn là 4). Chỉ một lần đăng nhập đúng mới đưa nó về 0. Vì vậy sau khi hết khóa, chỉ cần sai **một** lần là bị khóa lại 180 giây.
- Khi đã khóa, mã trả về đổi từ 401 sang 403 và thông báo nói rõ tài khoản bị khóa.

### 2.3 So với FR-02 trong README của SUT

| Nội dung | README (FR-02) | Thực tế | Bằng chứng |
|---|---|---|---|
| Mức tăng bộ đếm mỗi lần sai | "đúng 1 đơn vị" | 2 đơn vị | `login_attempts` đi 0 → 2 → 4 |
| Số lần sai dẫn tới khóa | "từ 3 lần trở lên" | 2 lần | Sau lần sai thứ hai, `locked_until` đã có giá trị |
| Thời gian khóa | "30 giây" | 180 giây | 403 ở giây 43, 60, 170; 200 ở giây 185 |

Nguyên nhân trong mã: `server.js` dòng 54 cộng 2 (`user.login_attempts + 2`), dòng 56 khóa khi bộ đếm ≥ 3, dòng 57 đặt thời hạn `Date.now() + 180000`. Kiểm tra khóa (dòng 40) đứng trước kiểm tra mật khẩu (dòng 46), nên mật khẩu đúng cũng bị từ chối.

Đề bài HW05 gọi đây là "3-fail login lockout". Trên SUT thật, ngưỡng là 2 lần sai.

---

## 3. Trạng thái dữ liệu

### 3.1 Dữ liệu có sẵn khi vừa bật backend

```
$ curl -s $B/api/products | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d), [p["id"] for p in d])'
5 [1, 2, 3, 4, 5]

$ curl -s $B/api/admin/users -H "Authorization: Bearer $ADMIN"
[{"id":1,"name":"Admin User","email":"admin@eshop.com","role":"admin","login_attempts":0,"locked_until":null,"shipping_address":null},
 {"id":2,"name":"Test User","email":"test@eshop.com","role":"user","login_attempts":0,"locked_until":null,"shipping_address":null}]

$ curl -s $B/api/admin/orders -H "Authorization: Bearer $ADMIN"
[]
```

- **2 user:** `admin@eshop.com` (admin) và `test@eshop.com` (user). Chỉ có **một** tài khoản người dùng thường.
- **5 sản phẩm:** id 1–5.
- **0 đơn hàng.**

### 3.2 Dữ liệu sau khi khởi động lại backend

| | Trước khi khởi động lại | Sau khi khởi động lại |
|---|---|---|
| Users | 5 (2 seed + 3 đăng ký thêm) | 2 (chỉ còn seed) |
| Orders | 5 | 0 |
| Products | 5 | 5 |
| Giỏ của `test@eshop.com` | 3005 dòng | `[]` |

```
# Sau khi khởi động lại:
users: 2 ['admin@eshop.com', 'test@eshop.com']
orders: 0
products: 5

$ curl -s $B/api/cart -H "Authorization: Bearer $TOKEN"
[]
[HTTP 200] [0.002807s]

$ curl -s -X POST $B/api/login -H 'Content-Type: application/json' -d '{"email":"ks_lock1@test.local","password":"Pass1234!"}'
{"error":"Invalid email or password"}
[HTTP 401] [0.016877s]
```

**Dữ liệu không còn sau khi khởi động lại.** Tài khoản đã đăng ký, đơn hàng, giỏ hàng và trạng thái khóa đều mất; DB trở về đúng seed. Nguyên nhân: `server.js` nạp `database.js`, và file này xóa rồi tạo lại toàn bộ bảng mỗi lần chạy.

Hai chi tiết đi kèm:

- **Token cấp trước khi khởi động lại vẫn dùng được** (các lệnh "sau khi khởi động lại" ở trên dùng token cũ và nhận 200). Token chỉ chứa `id`, nên sau khi reset nó trỏ tới bất kỳ tài khoản nào đang mang id đó.
- **Đăng ký không chặn trùng email.** Đăng ký cùng một email hai lần tạo ra hai bản ghi (id 3 và id 4), cả hai đều trả 200.

---

## 4. Đặc điểm ảnh hưởng tới thiết kế test hiệu năng

### 4.1 Theo từng endpoint

| Endpoint | Đầu vào cần tham số hóa | Giá trị phải lấy từ response trước | Chỗ assertion dễ yếu | Trạng thái tích lũy |
|---|---|---|---|---|
| `POST /api/login` | `email`, `password` từ CSV; mỗi người dùng ảo một tài khoản | Không | Mã 200 là đủ để biết thành công, nhưng phải kiểm thêm `token` có trong body vì các bước sau phụ thuộc vào nó | `login_attempts` và `locked_until` của từng tài khoản |
| `GET /api/products?search=` | Từ khóa từ CSV, phải mã hóa URL | Không | Từ khóa không khớp vẫn trả 200 với `[]`. Chỉ kiểm mã 200 thì không biết tìm kiếm có trả dữ liệu hay không | Không; nhưng thời gian phụ thuộc số sản phẩm trong DB |
| `GET /api/products/:id` | `id` từ CSV | Có thể lấy `id` từ kết quả tìm kiếm thay vì CSV | **Yếu nhất:** id sai vẫn trả 200 với `{}`. Phải kiểm `id` trong body đúng bằng id đã gửi | Không |
| `POST /api/cart` | `id`, `quantity` từ CSV | `token` từ login; `name`, `price` từ response chi tiết | Mọi body đều nhận 200 và cùng một thông báo. Assertion trên response không phát hiện được body gửi sai | Giỏ trong bộ nhớ, mỗi request thêm một dòng, không bao giờ bị xóa |
| `POST /api/checkout` | `shipping_address` từ CSV | `token` từ login; `total_amount` tính từ `price` × `quantity` | Mọi body đều nhận 200. Nên kiểm `orderId` có mặt và là số | Bảng `orders` thêm một dòng mỗi request |

### 4.2 Hệ quả cho việc thiết kế

- **Chuẩn bị dữ liệu là bắt buộc và phải lặp lại sau mỗi lần reset.** Seed chỉ có một tài khoản người dùng thường. Tài khoản test phải được đăng ký lại sau mỗi lần bật backend, và file CSV tài khoản phải khớp với đợt đăng ký đó. Script đăng ký chỉ chạy một lần mỗi đợt, vì đăng ký trùng tạo ra bản ghi trùng.
- **Không dùng lại token giữa các lần reset.** Token cũ vẫn hợp lệ nhưng có thể trỏ tới tài khoản khác. Mỗi vòng lặp nên đăng nhập và lấy token mới.
- **Một tài khoản cho một người dùng ảo.** Giỏ hàng gắn với user id; nhiều thread dùng chung một tài khoản sẽ dồn hết vào một giỏ.
- **Luồng chính không được gửi mật khẩu sai.** Chỉ hai lần sai là tài khoản bị khóa 180 giây, và trong thời gian đó mọi vòng lặp dùng tài khoản này đều hỏng ở bước đăng nhập. Nếu muốn có đăng nhập sai trong kịch bản thì dùng nhóm tài khoản riêng, và coi 401/403 ở nhóm đó là kết quả mong đợi.
- **Thời gian khóa dài hơn nhiều kịch bản ngắn.** 180 giây là 3 phút: một tài khoản bị khóa ở đầu một lần chạy 5 phút sẽ bị loại khỏi hơn nửa thời gian chạy. Reset giữa các lần chạy bằng cách khởi động lại backend là cách nhanh nhất, và nó cũng đưa đơn hàng, giỏ hàng về 0.
- **Kiểu của `price` không ổn định.** Id chẵn trả chuỗi, id lẻ trả số. Phép trích giá để tính `total_amount` phải nhận được cả `30000000` lẫn `"28000000"`.
- **Từ khóa tìm kiếm phải mã hóa URL.** Không mã hóa thì từ khóa tiếng Việt nhận 400. CSV từ khóa không được chứa dấu `'`, nếu không sẽ sinh lỗi 500 không liên quan tới tải. Với chữ có dấu, từ khóa phải đúng hoa thường như tên sản phẩm.
- **Lỗi trả về không phải lúc nào cũng là JSON.** Lỗi 400 và 500 trả HTML. Bộ trích JSON trên một response lỗi sẽ không tìm thấy gì và làm hỏng các bước sau, nên cần giá trị mặc định cho biến trích và assertion kiểm mã trạng thái trước.
- **Lỗi ở bước sau có thể bị che.** Vì cart và checkout nhận mọi body, một lỗi ở bước trích `token`/`price` vẫn có thể cho ra chuỗi request "thành công" với dữ liệu rỗng, trừ khi thiếu token (401). Cần assertion ở từng bước, không chỉ ở bước cuối.
- **Dữ liệu seed quá nhỏ cho nhóm đọc.** Với 5 sản phẩm, tìm kiếm và xem chi tiết gần như không tạo việc cho DB. Kết quả đo trên 5 sản phẩm không đại diện cho một danh mục thật.
- **Mã trạng thái cần theo dõi khi phân tích:** 401 (thiếu token hoặc sai thông tin đăng nhập), 403 (token sai hoặc tài khoản bị khóa: cùng một mã cho hai nguyên nhân khác nhau), 400, 500.

### 4.3 Giỏ hàng tích lũy và bộ nhớ

Giỏ hàng tích lũy là điều đã kiểm chứng: sau 3000 lệnh `POST /api/cart` giỏ có 3005 dòng, sau 6000 lệnh `GET /api/cart` trả 444 KB.

```
$ curl -s $B/api/cart -H "Authorization: Bearer $TOKEN" -o /dev/null -w 'GET /api/cart: HTTP %{http_code}, %{size_download} byte, %{time_total}s\n'
GET /api/cart: HTTP 200, 444001 byte, 0.010377s
```

Ảnh hưởng của nó tới bộ nhớ tiến trình thì **chưa kết luận được ở quy mô này**. Phép đối chứng trên một backend vừa bật:

| Thời điểm | RSS của `node server.js` |
|---|---|
| Mới bật | 68 988 kB |
| Sau 3000 `GET /api/products/1` | 104 312 kB |
| Sau 6000 `GET /api/products/1` | 105 556 kB |
| Sau 3000 `POST /api/cart` | 97 068 kB |
| Sau 6000 `POST /api/cart` | 104 112 kB |

RSS tăng khoảng 35 MB chỉ nhờ 3000 lệnh GET không đụng tới giỏ, và 6000 dòng giỏ thêm vào sau đó không làm nó vượt mức ấy. Mức tăng ban đầu vì thế không quy được cho giỏ hàng. Ở lượt khảo sát đầu (chưa có đối chứng), RSS đi từ 71 916 kB lên 102 888 kB sau 3000 `POST /api/cart`; con số đó nhìn riêng thì giống rò rỉ bộ nhớ, nhưng phép đối chứng cho thấy nó không chứng minh được điều này.

Hệ quả thiết kế: trần bộ nhớ phải được đo trong bài soak với số request lớn hơn nhiều, và cần theo dõi RSS theo thời gian thay vì so hai điểm đầu cuối.

---

## 5. Xếp nhóm endpoint

| Nhóm | Endpoint | Lý do |
|---|---|---|
| **Auth-heavy** | `POST /api/login` | Xác thực danh tính và cấp JWT. Mỗi request đọc bảng `users`, và **ghi** vào bảng này cả khi thành công (đặt bộ đếm về 0) lẫn khi sai (tăng bộ đếm, đặt thời hạn khóa). Kết quả phụ thuộc trạng thái khóa của từng tài khoản. |
| **Read-heavy** | `GET /api/products?search=` | Chỉ đọc, không cần token, không đổi trạng thái. Truy vấn `LIKE '%...%'` phải quét cả bảng `products`, nên chi phí tăng theo số sản phẩm. |
| **Read-heavy** | `GET /api/products/:id` | Chỉ đọc, không cần token, tra một bản ghi theo khóa chính. |
| **Transactional** | `POST /api/cart` | Cần token, thay đổi trạng thái phía máy chủ (giỏ của người dùng). Trạng thái này nằm trong bộ nhớ tiến trình, không ghi DB. |
| **Transactional** | `POST /api/checkout` | Cần token, tạo một đơn hàng: chèn một dòng vào bảng `orders` trong SQLite. Đây là thao tác ghi DB duy nhất của nhóm này. |

Hai lưu ý về cách xếp:

- **Login cũng là một thao tác ghi.** Về bản chất nghiệp vụ nó thuộc nhóm xác thực, nhưng về tải thì mỗi lần đăng nhập thành công là một lệnh `UPDATE` trên SQLite. Trong workflow này, mỗi vòng lặp tạo ra **hai** lệnh ghi DB (login và checkout) và hai lệnh đọc DB (search và detail); cart không chạm DB.
- **Cart là "transactional" theo nghĩa nghiệp vụ, không theo nghĩa cơ sở dữ liệu.** Nó đổi trạng thái của người dùng nhưng không có giao dịch DB nào. Thời gian đáp ứng của nó dự kiến phản ánh chi phí xác thực token và xử lý JSON hơn là chi phí lưu trữ.

Một vòng workflow đi qua cả ba nhóm theo thứ tự: auth (1 request) → read (2 request) → transactional (2 request).

---

## 6. Những điều chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Token không bao giờ hết hạn | Chỉ suy ra từ việc payload không có `exp` và mã nguồn gọi `jwt.sign` không kèm thời hạn. Chưa thử dùng một token sau thời gian dài. |
| Giỏ hàng làm tăng bộ nhớ tiến trình | Chưa kết luận được (mục 4.3). Cần soak test. |
| Thời điểm hết khóa chính xác tới từng giây | Chỉ biết nằm giữa giây 170 và 185. Giá trị 180 giây lấy từ `locked_until` và mã nguồn. |
| Hành vi khi nhiều request đồng thời | Chưa thử. Mọi lệnh trong khảo sát này chạy tuần tự, từng cái một. Chưa biết bộ đếm đăng nhập sai có bị cập nhật sai khi nhiều request cùng lúc, hay SQLite có trả lỗi khi nhiều lệnh ghi dồn dập. |
| Thời gian đáp ứng khi có tải | Chưa đo. Các con số 2–25 ms là của từng lệnh đơn lẻ trên backend rảnh. |
| Chi phí tìm kiếm khi DB có nhiều sản phẩm | Chưa thử; chỉ khảo sát với 5 sản phẩm seed. Nhận định "quét cả bảng" dựa trên dạng câu truy vấn trong mã nguồn. |
| Lỗi 500 của `POST /api/checkout` | Mã nguồn có nhánh trả 500 khi lệnh chèn DB lỗi, nhưng chưa tìm được đầu vào nào kích hoạt nó. |
| Hành vi của `POST /api/cart` và `POST /api/checkout` khi thiếu `Content-Type` | Chưa thử (chỉ thử ở login). |

## 7. Trạng thái sau khảo sát

Backend đã được khởi động lại để nạp lại seed, xác nhận, rồi tắt:

```
users: 2 [('admin@eshop.com', 0, None), ('test@eshop.com', 0, None)]
orders: 0
products: 5
[backend tắt]
cổng 3000 trống
```

Không còn tài khoản nào bị khóa, không còn tài khoản khảo sát. Backend đang tắt, như trước khi bắt đầu khảo sát. Lượt gọi cuối (khao_sat_3.log) để lại một đơn hàng trong file SQLite trên đĩa; đơn này sẽ bị xóa ở lần bật backend kế tiếp, vì mỗi lần bật đều nạp lại seed.
