# Quy Trình Index

Indexing là tác vụ CLI, không nên chạy như request đọc thông thường của MCP server.

## Index Repository

```powershell
python scripts\index_repository.py --project-id order-system --repository-path C:\work\order-system
```

Pipeline:

1. Validate repository path nằm trong `REPOSITORY_ALLOWED_ROOTS`.
2. Tạo hoặc cập nhật project/repository metadata.
3. Tạo `index_runs` với trạng thái `RUNNING`.
4. Tính hash file.
5. Chạy Java analyzer bằng JDK Compiler Tree API.
6. Parse Spring annotations.
7. Parse MyBatis XML bằng `lxml`.
8. Normalize SQL động ở mức conservative.
9. Tokenize và phân tích SQL nội bộ.
10. Tạo node/edge graph.
11. Ghi graph vào SQLite bằng SQLAlchemy.
12. Cập nhật `source_files`.
13. Mark index run `COMPLETED` hoặc `FAILED`.

## Chạy Lại An Toàn

Node ID và edge ID ổn định:

```text
edge_id = source_id + "|" + relationship_type + "|" + target_id
```

Vì vậy chạy index lại sẽ update bản ghi hiện có thay vì tạo trùng.

## Xử Lý Lỗi

- Một file Java lỗi không nên làm hỏng toàn bộ index nếu phần còn lại vẫn phân tích được.
- SQL không hỗ trợ trả `PARTIAL` hoặc `FAILED`.
- Lỗi nghiêm trọng được ghi vào `index_runs.error_message`.
- Nội dung lỗi được sanitize trước khi trả qua CLI/MCP.

## Export Graph UI Sau Index

```powershell
python scripts\export_graph_ui.py --project-id order-system --output-path data\graph-ui\order-system-graph.html
```

File HTML là artifact tĩnh để xem node/edge, không cần server đang chạy.
