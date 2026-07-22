# Công Cụ MCP

MCP tools trả JSON-compatible object. Tool không đọc file tùy ý, không chạy shell tùy ý, và không mở SQLAlchemy session trực tiếp.

## Công Cụ Trạng Thái

`get_server_info`

- Trả version, environment, transport, capabilities.
- Trả trạng thái SQLite metadata và SQLite Knowledge Graph.

`get_project_index_status`

- Trả trạng thái index gần nhất của project.
- Dùng metadata từ SQLite.

## Công Cụ Knowledge Graph

`get_knowledge_schema`

- Trả danh sách node types và edge types.
- Không cần graph data.

`get_project_knowledge_map`

- Tool nên gọi đầu tiên khi AI cần hiểu project.
- Trả catalog endpoint, class, method, mapper, SQL, table, requirement, test.
- Không đọc source file.

`export_project_graph`

- Trả node/edge giới hạn để render UI hoặc context ngoài.

## Công Cụ Code Flow

`search_symbol`

Input ví dụ:

```json
{
  "project_id": "order-system",
  "query": "approve",
  "limit": 10
}
```

`get_symbol`

- Lấy node theo stable ID.

`trace_code_flow`

- Trace outgoing relationships từ một node.

`explain_endpoint_flow`

Input ví dụ:

```json
{
  "project_id": "order-system",
  "http_method": "POST",
  "path": "/orders/{id}/approve",
  "max_depth": 8
}
```

## Công Cụ Database Usage

`find_table_usage`

Input ví dụ:

```json
{
  "project_id": "order-system",
  "table": "TB_ORDER",
  "schema": "ORDER_APP",
  "limit": 20
}
```

`get_table_detail`

- Trả node table và thông tin column nếu đã sync/index.

## Công Cụ Requirement Và Task

`index_requirements`

- Đọc `.md`, `.txt`, `.docx`, `.pdf` từ allow-list.
- Tạo node `Requirement` và `AcceptanceCriterion`.

`find_task_commits`

- Tìm commit match task ID.

`summarize_task_changes`

- Tổng hợp commit, file, Java/MyBatis/SQL/test impact.
- Không gửi raw diff lớn cho AI.

## Công Cụ Markdown Summary

`generate_semantic_summary_markdown`

- Tạo file `.md` tổng kết semantic từ Java analyzer.
- Không gọi API AI.
- Có evidence theo file/line.
