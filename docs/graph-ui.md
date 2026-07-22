# Giao Diện Graph

Graph UI là file HTML tĩnh để xem Knowledge Graph đã index hoặc graph demo.

## Demo UI

```powershell
python scripts\export_graph_ui.py --project-id order-system --demo --output-path data\graph-ui\order-system-demo-graph.html
```

## UI Từ Graph Thật Trong SQLite

Sau khi chạy `index_repository.py`:

```powershell
python scripts\export_graph_ui.py --project-id order-system --output-path data\graph-ui\order-system-graph.html
```

Mở file HTML trong browser:

```text
data\graph-ui\order-system-graph.html
```

## Tính Năng

- Hiển thị node và edge.
- Filter theo nhóm node: `Dự án`, `File`, `Java`, `API/Spring`, `MyBatis`, `SQL/Database`, `Requirement`, `Test`, `Git/Task`.
- Filter theo loại node.
- Filter theo quan hệ bằng lời nói, ví dụ “được xử lý bởi”, “gọi method”, “thực thi”, “đọc dữ liệu từ”, “ghi dữ liệu vào”, “có cột”.
- Click node để xem properties và evidence.
- Có tốc độ layout/room đã giảm để graph ổn định hơn khi xem.
- Không gọi API ngoài.
- Không đọc source file từ browser.

## Khi UI Trống

Kiểm tra:

- Đã chạy `python scripts/init_sqlite_storage.py`.
- Đã chạy `python scripts/index_repository.py`.
- `project_id` khi export đúng với project đã index.
- Repository path nằm trong `REPOSITORY_ALLOWED_ROOTS`.
