# Hướng Dẫn Từng Bước: Cài Đặt, Setup MCP Và Mở UI

Tài liệu này hướng dẫn chạy Engineering Intelligence MCP trên Windows từ máy mới đến lúc AI/MCP client đọc được Knowledge Graph và mở được UI HTML.

Project này:
- Dùng SQLite local qua Python để lưu metadata và Knowledge Graph.
- Dùng JDK để phân tích Java source bằng JDK Compiler Tree API.

Ví dụ trong tài liệu dùng hai thư mục:

```text
C:\work\engineering-intelligence-mcp
C:\work\order-system
```

Trong đó:

- `C:\work\engineering-intelligence-mcp` là thư mục project MCP này.
- `C:\work\order-system` là project Java thật cần phân tích.

## 1. Cài Phần Mềm Nền

Cần cài:

- Python 3.11 trở lên.
- JDK 17 trở lên.
- Git.

Có thể cài bằng `winget` trong PowerShell:

```powershell
winget install Python.Python.3.13
winget install EclipseAdoptium.Temurin.17.JDK
winget install Git.Git
```

Nếu bạn đang dùng Python `3.14.3`, vẫn có thể chạy nếu dependency cài được. Nếu gặp lỗi khi cài package như `JPype1`, `PyMuPDF`, hoặc `mcp`, dùng Python 3.13 sẽ ổn định hơn.

Kiểm tra sau khi cài:

```powershell
python --version
java -version
javac -version
git --version
```

Kiểm tra SQLite có sẵn trong Python:

```powershell
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

Nếu lệnh này in ra version SQLite thì không cần cài thêm SQLite.

## 2. Lấy Source Project MCP

Nếu project đã có sẵn trong máy, vào thư mục đó:

```powershell
cd C:\work\engineering-intelligence-mcp
```

Nếu lấy từ Git repository nội bộ:

```powershell
cd C:\work
git clone URL_REPOSITORY_NOI_BO engineering-intelligence-mcp
cd C:\work\engineering-intelligence-mcp
```

## 3. Tạo Virtual Environment

Tại thư mục MCP project:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Nếu PowerShell báo không cho chạy script:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Đóng PowerShell, mở lại, rồi chạy:

```powershell
cd C:\work\engineering-intelligence-mcp
.\.venv\Scripts\Activate.ps1
```

## 4. Cài Dependency Python

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .
```

Kiểm tra package chính:

```powershell
python -c "import engineering_mcp; print(engineering_mcp.__file__)"
```

Nếu lệnh in ra đường dẫn trong `src\engineering_mcp`, project đã được cài đúng.

## 5. Tạo File `.env`

Tạo file cấu hình:

```powershell
copy .env.example .env
```

Mở `.env` và chỉnh tối thiểu như sau:

```env
APP_ENV=development
LOG_LEVEL=INFO

SQLALCHEMY_DATABASE_URL=sqlite:///data/engineering_intelligence.db
GRAPH_BACKEND=sqlite

JAVA_COMMAND=java
JAVAC_COMMAND=javac
JAVA_ANALYZER_CLASSPATH=tools/java-ast-indexer/build

REPOSITORY_ALLOWED_ROOTS=.,C:\work\order-system

MCP_TRANSPORT=stdio
```

Ý nghĩa quan trọng:

- `SQLALCHEMY_DATABASE_URL`: file SQLite local để lưu metadata và graph.
- `GRAPH_BACKEND=sqlite`: graph dùng SQLite, không dùng server ngoài.
- `JAVA_ANALYZER_CLASSPATH`: nơi chứa Java analyzer sau khi build.
- `REPOSITORY_ALLOWED_ROOTS`: danh sách thư mục mà tool được phép đọc. Nếu project Java thật nằm ở thư mục khác, thêm đường dẫn đó vào đây.
- `MCP_TRANSPORT=stdio`: MCP client sẽ chạy server qua stdin/stdout.

## 6. Build Java Analyzer

Chạy:

```powershell
tools\java-ast-indexer\build.bat
```

Kiểm tra class đã được build:

```powershell
dir tools\java-ast-indexer\build\com\company\indexer
```

Nếu thấy `JavaAstIndexer.class`, build thành công.

Nếu lỗi `javac is not recognized`, cần sửa `PATH` của JDK. Kiểm tra:

```powershell
where javac
```

## 7. Khởi Tạo SQLite Storage

Chạy:

```powershell
python scripts\init_sqlite_storage.py
```

Kết quả mong đợi:

```json
{
  "status": "COMPLETED",
  "graph_backend": "sqlite"
}
```

File database sẽ được tạo tại:

```text
data\engineering_intelligence.db
```

Các bảng quan trọng:

```text
projects
repositories
index_runs
source_files
knowledge_nodes
knowledge_edges
```

## 8. Kiểm Tra MCP Server

Chạy:

```powershell
python -m engineering_mcp.main --check
```

Kết quả cần có:

```json
{
  "graph": {
    "available": true,
    "uri": "sqlite",
    "database": "knowledge_graph"
  }
}
```

Nếu `available` là `true`, server đã đọc được SQLite Knowledge Graph storage.

## 9. Chạy Demo Có Sẵn

Trước khi index project thật, nên chạy demo để kiểm tra pipeline:

```powershell
python scripts\run_local_demo.py
```

Demo sẽ phân tích sample Java/MyBatis/SQL và in ra flow:

```text
POST /orders/{id}/approve
OrderController.approve
OrderService.approveOrder
OrderMapper.updateOrderStatus
UPDATE TB_ORDER
TB_ORDER.APPROVAL_STATUS
```

Export UI demo:

```powershell
python scripts\export_graph_ui.py --project-id order-system --demo --output-path data\graph-ui\order-system-demo-graph.html
```

Mở file:

```text
data\graph-ui\order-system-demo-graph.html
```

## 10. Chọn `project-id`

`project-id` là mã bạn tự đặt cho project cần phân tích.

Quy ước nên dùng:

```text
order-system
customer-portal
payment-core
admin-backend
```

Ví dụ trong tài liệu dùng:

```text
order-system
```

Sau khi đã chọn, dùng cùng một `project-id` cho mọi lệnh:

- index repository
- export UI
- gọi MCP tools
- task summary
- requirement indexing

## 11. Index Project Java Thật

Ví dụ project Java thật nằm tại:

```text
C:\work\order-system
```

Chạy:

```powershell
python scripts\index_repository.py `
  --project-id order-system `
  --repository-path C:\work\order-system `
  --repository-id order-system-backend `
  --repository-name backend
```

Kết quả thành công:

```json
{
  "status": "COMPLETED",
  "files_scanned": 120,
  "symbols_found": 900,
  "warnings": []
}
```

Nếu project lớn, số file/symbol sẽ khác. Nếu có warning, đọc warning trước khi kết luận graph thiếu dữ liệu.

## 12. Kiểm Tra Graph Sau Khi Index

Kiểm tra endpoint mẫu:

```powershell
python scripts\inspect_graph.py --node-id "endpoint:order-system:POST:/orders/{id}/approve" --trace --max-depth 8
```

Nếu chưa biết node ID, sau khi gắn MCP có thể dùng `search_symbol`, hoặc mở Graph UI ở bước sau để tìm.

## 13. Export Và Mở Graph UI

Tạo UI từ graph thật trong SQLite:

```powershell
python scripts\export_graph_ui.py `
  --project-id order-system `
  --output-path data\graph-ui\order-system-graph.html
```

Mở file:

```text
data\graph-ui\order-system-graph.html
```

UI có các phần:

- `Tìm Kiếm`: tìm node theo id, tên, path, table, endpoint.
- `Nhóm Node`: lọc theo `Dự án`, `File`, `Java`, `API/Spring`, `MyBatis`, `SQL/Database`, `Requirement`, `Test`, `Git/Task`.
- `Loại Node`: lọc theo node type cụ thể.
- `Quan Hệ`: lọc theo câu hiển thị như “được xử lý bởi”, “gọi method”, “thực thi”, “đọc dữ liệu từ”, “ghi dữ liệu vào”, “có cột”.
- Panel bên phải: xem properties, evidence, confidence, resolution.

UI là HTML tĩnh:

- Không cần MCP server đang chạy.
- Không gọi API ngoài.
- Không đọc source file từ browser.
- Dữ liệu graph đã được nhúng vào file HTML.

## 14. Setup MCP Client

MCP server chạy bằng command:

```powershell
C:\work\engineering-intelligence-mcp\.venv\Scripts\python.exe -m engineering_mcp.main
```

Cấu hình MCP client dạng JSON:

```json
{
  "command": "C:\\work\\engineering-intelligence-mcp\\.venv\\Scripts\\python.exe",
  "args": ["-m", "engineering_mcp.main"],
  "cwd": "C:\\work\\engineering-intelligence-mcp",
  "env": {
    "APP_ENV": "development",
    "LOG_LEVEL": "INFO",
    "SQLALCHEMY_DATABASE_URL": "sqlite:///data/engineering_intelligence.db",
    "GRAPH_BACKEND": "sqlite",
    "REPOSITORY_ALLOWED_ROOTS": ".,C:\\work\\order-system",
    "JAVA_COMMAND": "java",
    "JAVAC_COMMAND": "javac",
    "JAVA_ANALYZER_CLASSPATH": "tools/java-ast-indexer/build",
    "MCP_TRANSPORT": "stdio"
  }
}
```

Nếu MCP client không hỗ trợ `env` trong JSON, giữ các giá trị trong file `.env`. Server sẽ tự đọc `.env` từ `cwd`.

Nếu MCP client dùng file `mcp.config.js`, thêm server như sau:

```javascript
module.exports = {
  mcpServers: {
    engineeringIntelligence: {
      command: "C:\\work\\engineering-intelligence-mcp\\.venv\\Scripts\\python.exe",
      args: ["-m", "engineering_mcp.main"],
      cwd: "C:\\work\\engineering-intelligence-mcp",
      env: {
        APP_ENV: "development",
        LOG_LEVEL: "INFO",
        SQLALCHEMY_DATABASE_URL: "sqlite:///data/engineering_intelligence.db",
        GRAPH_BACKEND: "sqlite",
        REPOSITORY_ALLOWED_ROOTS: ".,C:\\work\\order-system",
        JAVA_COMMAND: "java",
        JAVAC_COMMAND: "javac",
        JAVA_ANALYZER_CLASSPATH: "tools/java-ast-indexer/build",
        MCP_TRANSPORT: "stdio"
      }
    }
  }
};
```

Nếu `mcp.config.js` của client đang dùng ESM thay vì CommonJS, dùng dạng này:

```javascript
export default {
  mcpServers: {
    engineeringIntelligence: {
      command: "C:\\work\\engineering-intelligence-mcp\\.venv\\Scripts\\python.exe",
      args: ["-m", "engineering_mcp.main"],
      cwd: "C:\\work\\engineering-intelligence-mcp",
      env: {
        APP_ENV: "development",
        LOG_LEVEL: "INFO",
        SQLALCHEMY_DATABASE_URL: "sqlite:///data/engineering_intelligence.db",
        GRAPH_BACKEND: "sqlite",
        REPOSITORY_ALLOWED_ROOTS: ".,C:\\work\\order-system",
        JAVA_COMMAND: "java",
        JAVAC_COMMAND: "javac",
        JAVA_ANALYZER_CLASSPATH: "tools/java-ast-indexer/build",
        MCP_TRANSPORT: "stdio"
      }
    }
  }
};
```

Trong đó:

- `engineeringIntelligence` là tên server hiển thị trong MCP client.
- `command` nên trỏ thẳng tới Python trong `.venv`.
- `cwd` phải là thư mục project MCP, để server đọc đúng `.env` và path tương đối.
- `REPOSITORY_ALLOWED_ROOTS` phải chứa thư mục project Java thật cần phân tích.

## 15. Kiểm Tra MCP Tools Sau Khi Gắn

Sau khi MCP client kết nối, gọi theo thứ tự:

```text
get_server_info
get_knowledge_schema
get_project_knowledge_map
search_symbol
explain_endpoint_flow
find_table_usage
```

Ví dụ input cho `get_project_knowledge_map`:

```json
{
  "project_id": "order-system",
  "limit": 25
}
```

Ví dụ input cho `search_symbol`:

```json
{
  "project_id": "order-system",
  "query": "approve",
  "limit": 10
}
```

Ví dụ input cho `explain_endpoint_flow`:

```json
{
  "project_id": "order-system",
  "http_method": "POST",
  "path": "/orders/{id}/approve",
  "max_depth": 8
}
```

Ví dụ input cho `find_table_usage`:

```json
{
  "project_id": "order-system",
  "table": "TB_ORDER",
  "limit": 20
}
```

## 16. Tạo Markdown Tổng Kết Ngữ Nghĩa

Sau khi index hoặc ít nhất build Java analyzer, có thể tạo báo cáo Markdown:

```powershell
python scripts\generate_markdown_summary.py `
  --project-id order-system `
  --repository-path C:\work\order-system `
  --output-path data\reports\order-system-semantic-summary.md
```

File tạo ra:

```text
data\reports\order-system-semantic-summary.md
```

Báo cáo này được tạo local từ phân tích deterministic, không cần API key AI.

## 17. Cập Nhật UI Khi Source Code Thay Đổi

Mỗi khi code Java/MyBatis/SQL thay đổi:

```powershell
python scripts\index_repository.py `
  --project-id order-system `
  --repository-path C:\work\order-system `
  --repository-id order-system-backend `
  --repository-name backend
```

Sau đó export lại UI:

```powershell
python scripts\export_graph_ui.py `
  --project-id order-system `
  --output-path data\graph-ui\order-system-graph.html
```

Mở lại file HTML để xem graph mới.

## 18. Lỗi Thường Gặp

### `No module named engineering_mcp`

Chưa cài project editable hoặc đang dùng sai virtual environment.

Chạy:

```powershell
cd C:\work\engineering-intelligence-mcp
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

### `sqlite3` Import Lỗi

Kiểm tra:

```powershell
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

Nếu lỗi, cài lại Python bản chính thức cho Windows. Project không cần SQLite server riêng.

### Xóa File `.db` Nhưng Không Tạo Lại

File `.db` chỉ được tạo lại khi có lệnh khởi tạo storage hoặc MCP server startup gọi phần khởi tạo schema.

Chạy từ thư mục project MCP:

```powershell
cd C:\work\engineering-intelligence-mcp
.\.venv\Scripts\Activate.ps1
python scripts\init_sqlite_storage.py
```

Hoặc:

```powershell
python -m engineering_mcp.main --check
```

Sau đó kiểm tra:

```powershell
dir data
```

Phải thấy:

```text
engineering_intelligence.db
```

Nếu không thấy file, kiểm tra biến môi trường:

```powershell
python -c "from engineering_mcp.config import get_settings; print(get_settings().sqlalchemy_database_url)"
```

Giá trị mặc định nên là:

```text
sqlite:///data/engineering_intelligence.db
```

Path SQLite tương đối hiện được neo theo thư mục project MCP, không theo thư mục đang đứng khi chạy lệnh.

### `Repository path is outside the configured allow-list`

Đường dẫn project Java chưa nằm trong `REPOSITORY_ALLOWED_ROOTS`.

Sửa `.env`:

```env
REPOSITORY_ALLOWED_ROOTS=.,C:\work\order-system
```

### `Java analyzer is not available`

Chưa build Java analyzer hoặc sai classpath.

Chạy:

```powershell
tools\java-ast-indexer\build.bat
```

Kiểm tra `.env`:

```env
JAVA_ANALYZER_CLASSPATH=tools/java-ast-indexer/build
```

### UI Không Có Node

Nguyên nhân thường gặp:

- Chưa chạy `index_repository.py`.
- Sai `project-id`.
- Project không có file Java/MyBatis trong thư mục được index.
- Java analyzer build lỗi.

Kiểm tra trạng thái index:

```powershell
python -m engineering_mcp.main --check
```

Sau đó chạy lại index và export UI.

### MCP Client Không Kết Nối Được

Kiểm tra command trong config MCP:

```text
C:\work\engineering-intelligence-mcp\.venv\Scripts\python.exe
```

Kiểm tra `cwd`:

```text
C:\work\engineering-intelligence-mcp
```

Kiểm tra server chạy được ngoài MCP client:

```powershell
cd C:\work\engineering-intelligence-mcp
.\.venv\Scripts\Activate.ps1
python -m engineering_mcp.main --check
```

## 19. Checklist Hoàn Thành

Máy đã sẵn sàng khi tất cả mục sau đều đạt:

- `python --version` chạy được.
- `java -version` chạy được.
- `javac -version` chạy được.
- `python -c "import sqlite3; print(sqlite3.sqlite_version)"` chạy được.
- `python -m pip install -r requirements.txt` thành công.
- `python -m pip install -e .` thành công.
- `tools\java-ast-indexer\build.bat` tạo được `JavaAstIndexer.class`.
- `python scripts\init_sqlite_storage.py` trả `COMPLETED`.
- `python -m engineering_mcp.main --check` trả graph `available=true`.
- `python scripts\index_repository.py ...` trả `COMPLETED`.
- `python scripts\export_graph_ui.py ...` tạo được HTML.
- MCP client gọi được `get_server_info`.
- MCP client gọi được `get_project_knowledge_map` với đúng `project_id`.

## 20. Luồng Sử Dụng Hằng Ngày

Khi làm việc bình thường:

1. Pull hoặc cập nhật source Java.
2. Chạy lại `index_repository.py`.
3. Export lại Graph UI nếu cần xem bằng browser.
4. Mở MCP client và hỏi qua tools graph.
5. Dùng `search_symbol`, `explain_endpoint_flow`, `find_table_usage`, `analyze_change_impact` để lấy context có evidence.

## 21. Setup Database Thật: Tibero Và Oracle

Project có hai loại database cần phân biệt:

- SQLite local: bắt buộc, dùng để lưu metadata và Knowledge Graph.
- Database nghiệp vụ như Tibero hoặc Oracle: tùy chọn, dùng để sync schema/table/column metadata vào Knowledge Graph.

SQLite đã được setup ở các bước trước. Phần dưới chỉ áp dụng khi muốn lấy metadata từ database thật.

### 21.1. Tibero Metadata Sync

Tibero đang được hỗ trợ ở mức metadata-only.

Project sẽ đọc:

- Schema.
- Table.
- Column.
- Comment nếu user có quyền đọc catalog.

Project không chạy SQL tùy ý và không cho phép thao tác ghi dữ liệu.

Chuẩn bị Tibero JDBC driver:

```text
drivers\tibero-jdbc.jar
```

Không commit file `.jar` này lên Git.

Sửa `.env`:

```env
TIBERO_HOST=10.10.10.20
TIBERO_PORT=8629
TIBERO_SID=ORDERDB
TIBERO_USERNAME=READONLY_USER
TIBERO_PASSWORD=your-password
TIBERO_JDBC_JAR=drivers/tibero-jdbc.jar
```

Khuyến nghị dùng user read-only. User này chỉ cần quyền đọc metadata catalog, ví dụ đọc `ALL_TAB_COMMENTS` và `ALL_TAB_COLUMNS`.

Chạy sync metadata:

```powershell
python scripts\sync_database_schema.py --project-id order-system --schema ORDER_APP
```

Kết quả thành công:

```json
{
  "status": "COMPLETED",
  "tables": 120,
  "nodes": 1800
}
```

Sau khi sync, export lại UI:

```powershell
python scripts\export_graph_ui.py `
  --project-id order-system `
  --output-path data\graph-ui\order-system-graph.html
```

Trong UI, table/column sẽ nằm trong nhóm:

```text
SQL/Database
```

Quan hệ table-column hiển thị là:

```text
có cột
```

Có thể kiểm tra table qua MCP tool:

```json
{
  "project_id": "order-system",
  "table": "TB_ORDER",
  "schema": "ORDER_APP"
}
```

Hoặc tìm usage:

```json
{
  "project_id": "order-system",
  "table": "TB_ORDER",
  "limit": 20
}
```

### 21.2. Oracle Metadata Sync

Oracle chưa được bật trong code hiện tại. Project hiện có connector hard-code cho Tibero.

Muốn hỗ trợ Oracle cần bổ sung:

```text
OracleJdbcConnector
OracleMetadataReader
ORACLE_* settings
--vendor oracle cho scripts\sync_database_schema.py
```

Cấu hình dự kiến:

```env
ORACLE_HOST=10.10.10.30
ORACLE_PORT=1521
ORACLE_SERVICE_NAME=ORCLPDB1
ORACLE_USERNAME=READONLY_USER
ORACLE_PASSWORD=your-password
ORACLE_JDBC_JAR=drivers/ojdbc11.jar
```

Oracle JDBC URL dự kiến:

```text
jdbc:oracle:thin:@//10.10.10.30:1521/ORCLPDB1
```

Driver class:

```text
oracle.jdbc.OracleDriver
```

Metadata catalog thường dùng:

```text
ALL_TAB_COMMENTS
ALL_TAB_COLUMNS
ALL_CONSTRAINTS
ALL_CONS_COLUMNS
ALL_INDEXES
ALL_IND_COLUMNS
```

Sau khi implement Oracle adapter, command nên có dạng:

```powershell
python scripts\sync_database_schema.py `
  --project-id order-system `
  --vendor oracle `
  --schema ORDER_APP
```

Hiện tại command trên chưa chạy được cho Oracle cho đến khi code Oracle adapter được bổ sung.

### 21.3. Nguyên Tắc An Toàn Database

Project không sửa dữ liệu trong database nghiệp vụ.

Cần phân biệt:

- Database nghiệp vụ như Tibero/Oracle: chỉ đọc metadata.
- SQLite local của tool: có ghi dữ liệu index, Knowledge Graph và báo cáo cache.

Các lớp bảo vệ hiện tại:

- Dùng account read-only.
- Không dùng account owner, DBA hoặc account ứng dụng có quyền ghi.
- Không log password.
- Không expose arbitrary SQL execution.
- MCP không có tool cho phép người dùng nhập SQL để chạy lên database.
- `sync_database_schema.py` chỉ gọi metadata reader, không chạy nghiệp vụ.
- JDBC connection phải bật được read-only mode; nếu bật thất bại, quá trình sync dừng.
- Trước mỗi `cursor.execute`, query được kiểm tra bằng read-only guard.
- Chỉ cho phép query metadata bắt đầu bằng `SELECT` hoặc `WITH`.
- Chặn `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `ALTER`, `DROP`, `CREATE`, `TRUNCATE`.
- Chặn `CALL`, `EXEC`, `COMMIT`, `ROLLBACK` và stored procedure execution.
- Chỉ sync metadata cần thiết vào SQLite Knowledge Graph.

Nếu muốn kiểm tra nhanh trong source:

```powershell
Select-String -Path src\engineering_mcp\database_intelligence\*.py -Pattern "cursor.execute"
```

Điểm `cursor.execute` của external database nằm trong `metadata_reader.py` và đi qua read-only guard trước khi chạy.
