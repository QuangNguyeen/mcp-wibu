# Cài Đặt Tibero

Tibero integration dùng JayDeBeApi, JPype1 và Tibero JDBC Driver JAR. Tính năng này metadata-only, không expose arbitrary SQL execution.

Project không sửa data trong Tibero. Dữ liệu được ghi duy nhất là metadata đã đọc được vào SQLite local của công cụ.

## Biến Môi Trường

```env
TIBERO_HOST=
TIBERO_PORT=8629
TIBERO_SID=
TIBERO_USERNAME=
TIBERO_PASSWORD=
TIBERO_JDBC_JAR=
```

`TIBERO_PASSWORD` được đọc bằng `SecretStr` và không được log.

## JDBC Driver

Đặt Tibero JDBC JAR trong thư mục local không commit vào Git, ví dụ:

```text
drivers/tibero-jdbc.jar
```

Sau đó cấu hình:

```env
TIBERO_JDBC_JAR=drivers/tibero-jdbc.jar
```

## Đồng Bộ Metadata

```powershell
python scripts\sync_database_schema.py --project-id order-system --schema ORDER_APP
```

Lệnh đọc metadata:

- Schemas.
- Tables.
- Columns.
- Comments nếu account có quyền.

Kết quả được ghi vào SQLite Knowledge Graph dưới dạng `Table`, `Column` và quan hệ hiển thị là “có cột”. Đây là file SQLite local, không phải database nghiệp vụ.

MVP hiện tại chưa sync primary key, foreign key và index từ database thật. Các loại metadata này nên được bổ sung bằng metadata reader riêng, vẫn đi qua read-only guard.

## Quy Tắc An Toàn

- Dùng account read-only.
- Không dùng account owner, DBA hoặc account ứng dụng có quyền ghi.
- JDBC connection phải bật được read-only mode. Nếu driver không bật được, quá trình sync sẽ dừng.
- Trước mỗi `cursor.execute`, SQL được kiểm tra bằng read-only guard.
- Chỉ cho phép metadata query bắt đầu bằng `SELECT` hoặc `WITH`.
- Không chạy `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `ALTER`, `DROP`, `CREATE`, `TRUNCATE`.
- Không chạy `CALL`, `EXEC`, `COMMIT`, `ROLLBACK` hoặc stored procedure execution.
- Không nhận SQL từ người dùng để chạy lên database.
- Không log password.
- Metadata query cần có thể cấu hình theo phiên bản/quyền Tibero.
