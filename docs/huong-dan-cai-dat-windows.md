# Hướng Dẫn Cài Đặt Và Chạy Trên Windows

Tài liệu này hướng dẫn chạy Engineering Intelligence MCP trên Windows mà không cần graph database ngoài. Knowledge Graph được lưu trong SQLite tại `data/engineering_intelligence.db`.

## 1. Cài Phần Mềm Cần Thiết

Cài các thành phần sau:

- Python 3.11 hoặc mới hơn.
- JDK 17 hoặc mới hơn.
- Git.
- Visual Studio Code hoặc editor tương đương.

Kiểm tra:

```powershell
python --version
java -version
javac -version
git --version
```

## 2. Tạo Môi Trường Python

Tại thư mục project:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e .
```

Nếu PowerShell chặn script activation:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Sau đó mở lại PowerShell và chạy lại activation.

## 3. Tạo File `.env`

```powershell
copy .env.example .env
```

Cấu hình tối thiểu:

```env
APP_ENV=development
LOG_LEVEL=INFO
SQLALCHEMY_DATABASE_URL=sqlite:///data/engineering_intelligence.db
GRAPH_BACKEND=sqlite
REPOSITORY_ALLOWED_ROOTS=.
MCP_TRANSPORT=stdio
```

Nếu muốn index project Java thật tại `C:\work\order-system`:

```env
REPOSITORY_ALLOWED_ROOTS=.,C:\work\order-system
```

## 4. Khởi Tạo SQLite

```powershell
python scripts\init_sqlite_storage.py
```

Kết quả mong đợi có `status` là `COMPLETED` và danh sách bảng, bao gồm:

- `projects`
- `repositories`
- `index_runs`
- `source_files`
- `knowledge_nodes`
- `knowledge_edges`

## 5. Kiểm Tra Server

```powershell
python -m engineering_mcp.main --check
```

Kết quả graph phải có:

```json
{
  "available": true,
  "uri": "sqlite",
  "database": "knowledge_graph"
}
```

## 6. Build Java Analyzer

```powershell
tools\java-ast-indexer\build.bat
```

Nếu lệnh lỗi `javac is not recognized`, cần cài JDK và thêm `bin` của JDK vào `PATH`.

## 7. Chạy Demo Local

```powershell
python scripts\run_local_demo.py
```

Demo sẽ tạo sample Java project, sample Git repository, index graph vào SQLite, và tạo HTML UI.

Export UI demo:

```powershell
python scripts\export_graph_ui.py --project-id order-system --demo --output-path data\graph-ui\order-system-demo-graph.html
```

Mở file:

```text
data\graph-ui\order-system-demo-graph.html
```

## 8. Index Project Java Thật

Ví dụ project thật nằm tại `C:\work\order-system`:

```powershell
python scripts\index_repository.py `
  --project-id order-system `
  --repository-path C:\work\order-system `
  --repository-id order-system-backend `
  --repository-name backend
```

Sau khi index xong:

```powershell
python scripts\export_graph_ui.py --project-id order-system --output-path data\graph-ui\order-system-graph.html
```

## 9. Inspect Graph

Trace từ endpoint:

```powershell
python scripts\inspect_graph.py --node-id "endpoint:order-system:POST:/orders/{id}/approve" --trace --max-depth 8
```

Tìm node bằng MCP tool hoặc dùng UI HTML đã export.

## 10. Chạy MCP Server

```powershell
python -m engineering_mcp.main
```

Cấu hình MCP client:

```json
{
  "command": "python",
  "args": ["-m", "engineering_mcp.main"],
  "cwd": "C:\\work\\engineering-intelligence-mcp"
}
```

## 11. Tạo Markdown Tổng Kết Ngữ Nghĩa

```powershell
python scripts\generate_markdown_summary.py `
  --project-id order-system `
  --repository-path C:\work\order-system `
  --output-path data\reports\order-system-semantic-summary.md
```

File `.md` được tạo từ AST và graph context local. Không cần API key AI.

## 12. Lỗi Thường Gặp

`Repository path is outside the configured allow-list`:

- Thêm đường dẫn project vào `REPOSITORY_ALLOWED_ROOTS`.
- Dùng đường dẫn tuyệt đối, ví dụ `C:\work\order-system`.

`Java analyzer is not available`:

- Chạy `tools\java-ast-indexer\build.bat`.
- Kiểm tra `JAVA_ANALYZER_CLASSPATH=tools/java-ast-indexer/build`.

`No graph nodes found`:

- Chưa chạy `index_repository.py`.
- Sai `project_id`.
- Project không có file Java/MyBatis phù hợp để index.

## 13. Bảo Mật

- Không cần password graph database ngoài.
- Không thực thi SQL tùy ý.
- Không đọc file ngoài allow-list.
- Không chạy lệnh shell từ nội dung source, comment, requirement hoặc commit message.
