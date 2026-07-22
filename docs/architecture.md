# Kiến Trúc

Engineering Intelligence MCP là modular monolith bằng Python. MCP chỉ là lớp giao tiếp; business logic nằm trong application services, analyzers và repositories.

```mermaid
flowchart TD
    Client[AI hoặc MCP Client] --> MCP[MCP Tools]
    MCP --> Services[Application Services]
    Services --> Java[JDK Java Analyzer]
    Services --> Spring[Spring Analyzer]
    Services --> MyBatis[MyBatis XML Parser]
    Services --> SQL[SQL Analyzer Nội Bộ]
    Services --> Git[Git Intelligence]
    Services --> Req[Requirement Reader]
    Services --> Repo[Repository Interfaces]
    Repo --> SQLite[(SQLite)]
    SQLite --> Metadata[Metadata Tables]
    SQLite --> KG[knowledge_nodes / knowledge_edges]
```

## Nguyên Tắc

- Phân tích deterministic trước, AI chỉ đọc kết quả.
- Không dùng Tree-sitter.
- Không dùng SQLGlot.
- Không yêu cầu API key AI.
- Không yêu cầu graph database ngoài.
- Không đọc file ngoài allow-list.
- MCP tools không mở session SQLAlchemy trực tiếp.

## Các Lớp Chính

`mcp/tools`:

- Định nghĩa tool input/output.
- Gọi application services.
- Không parse Java, SQL, Git hoặc requirement trực tiếp.

`application/services`:

- Điều phối use case: index, search, trace, impact, summary.
- Phụ thuộc repository protocol.
- Dùng `asyncio.to_thread` khi gọi IO đồng bộ.

`code_intelligence`:

- Java analyzer wrapper.
- Spring endpoint/dependency extraction.
- MyBatis parser và linker.

`database_intelligence`:

- SQL tokenizer/parser nội bộ.
- Tibero metadata reader qua JDBC nếu được cấu hình.

`git_intelligence`:

- Match task ID.
- Tìm commit.
- Đọc diff từng commit match task với parent trực tiếp.

`infrastructure/relational`:

- SQLAlchemy models.
- SQLite engine/session.
- Repository implementations.
- SQLite Knowledge Graph repository.

## Lưu Trữ

SQLite lưu metadata và graph trong cùng file:

```text
data/engineering_intelligence.db
```

Graph được lưu bằng:

```text
knowledge_nodes
knowledge_edges
```

Node/edge dùng stable ID để index retry-safe và idempotent.

## Luồng Index Repository

```text
index_repository.py
  -> IndexingService
  -> Java/MyBatis/SQL analyzers
  -> SQLAlchemy repositories
  -> knowledge_nodes / knowledge_edges
```

Nếu một file phân tích lỗi, indexer ghi warning/error metadata thay vì làm hỏng toàn bộ project khi còn có thể tiếp tục.

## Luồng AI Đọc Graph

```text
AI
  -> MCP tool
  -> ProjectKnowledgeService / CodeFlowService
  -> SQLAlchemyKnowledgeGraphRepository
  -> SQLite graph tables
  -> JSON context có evidence/confidence/warnings
```

AI không cần biết database path và không truy cập source trực tiếp khi graph đã đủ context.
