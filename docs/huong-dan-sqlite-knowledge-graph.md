# Hướng Dẫn SQLite Knowledge Graph

Project này dùng SQLite làm backend Knowledge Graph. Graph không còn phụ thuộc server ngoài. Node và edge được lưu qua SQLAlchemy trong cùng database metadata.

## 1. Bảng Graph

SQLite có hai bảng chính:

| Bảng | Vai trò |
| --- | --- |
| `knowledge_nodes` | Lưu node như `Endpoint`, `Class`, `Method`, `MyBatisStatement`, `SqlStatement`, `Table`, `Column`, `Requirement`, `TestCase`. |
| `knowledge_edges` | Lưu quan hệ giữa node. Khi hiển thị cho người dùng, quan hệ dùng lời nói như “được xử lý bởi”, “gọi method”, “thực thi”, “đọc dữ liệu từ”, “ghi dữ liệu vào”, “có cột”. |

Mỗi node có:

- `id`: domain ID ổn định.
- `project_id`: project sở hữu node.
- `labels_json`: danh sách label.
- `properties_json`: thuộc tính node.
- `evidence_json`: vị trí/bằng chứng nếu có.
- `search_text`: text phục vụ search đơn giản.

Mỗi edge có:

- `source_id`
- `target_id`
- `relationship_type`: mã nội bộ ổn định để máy xử lý.
- `display_text`: câu hiển thị tự nhiên cho UI/MCP context.
- `confidence`
- `resolution`
- `properties_json`
- `evidence_json`

## 2. Vì Sao Dùng SQLite

SQLite phù hợp khi:

- Muốn setup nhanh trên Windows.
- Không có quyền cài server graph.
- Muốn gửi kèm database file để demo/offline.
- Muốn AI đọc context qua MCP mà không cần truy cập database trực tiếp.

Đổi lại, traversal graph phức tạp sẽ không mạnh bằng graph database chuyên dụng. MVP ưu tiên tính dễ triển khai.

## 3. Khởi Tạo

```powershell
python scripts\init_sqlite_storage.py
```

Lệnh này gọi `initialize_database(engine)` và tạo toàn bộ bảng qua SQLAlchemy.

## 4. Ghi Graph Khi Index

Khi chạy:

```powershell
python scripts\index_repository.py --project-id order-system --repository-path C:\work\order-system
```

Pipeline thực hiện:

1. Tạo `index_runs`.
2. Quét file Java/XML/SQL.
3. Chạy Java analyzer bằng JDK Compiler Tree API.
4. Parse Spring endpoint và MyBatis XML.
5. Parse SQL bằng tokenizer/parser nội bộ.
6. Ghi node vào `knowledge_nodes`.
7. Ghi edge vào `knowledge_edges`.
8. Cập nhật file hash và trạng thái index.

## 5. AI Đọc Graph Như Thế Nào

AI không đọc SQLite trực tiếp. AI gọi MCP tools:

```text
get_knowledge_schema
get_project_knowledge_map
search_symbol
get_symbol
trace_code_flow
explain_endpoint_flow
find_table_usage
analyze_change_impact
```

Các tool trả JSON có cấu trúc. Ví dụ:

```json
{
  "id": "method:order-system:com.company.order.OrderService#approveOrder(java.lang.Long)",
  "labels": ["Method", "JavaMethod", "Symbol"],
  "properties": {
    "name": "approveOrder",
    "sourceFile": "src/main/java/com/company/order/OrderService.java"
  },
  "evidence": {
    "source_file": "src/main/java/com/company/order/OrderService.java",
    "source_line": 24,
    "extractor": "jdk-java-analyzer-v1"
  }
}
```

AI dùng JSON này để giải thích luồng, không tự đoán quan hệ.

## 6. Export UI

Graph có thể export thành HTML tĩnh:

```powershell
python scripts\export_graph_ui.py --project-id order-system --output-path data\graph-ui\order-system-graph.html
```

HTML này không gọi server, không gọi AI, không đọc source file. Dữ liệu graph đã được nhúng vào file.

## 7. Inspect Một Node

```powershell
python scripts\inspect_graph.py --node-id "endpoint:order-system:POST:/orders/{id}/approve" --trace --max-depth 8
```

Kết quả giúp kiểm tra endpoint có nối tới controller, service, mapper, SQL, table/column hay chưa.

## 8. Giới Hạn

- Search hiện tại là text search đơn giản trên `search_text`.
- Traversal chạy trong Python, có giới hạn depth và result limit.
- Chưa có Cypher hoặc query language graph riêng.
- Với codebase rất lớn, cần cân nhắc index incremental và tối ưu index SQLite.
