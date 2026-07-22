# Java AST Indexer

Đây là Java CLI nhỏ được Python MCP server gọi để trích xuất cấu trúc Java deterministic bằng JDK Compiler Tree API.

## Build Trên Windows

```powershell
tools\java-ast-indexer\build.bat
```

## Chạy Thử Trên Windows

```powershell
java -cp tools\java-ast-indexer\build com.company.indexer.JavaAstIndexer C:\work\order-system
```

Output là JSON Lines. CLI này không cần Spring Boot, Maven, Tree-sitter hoặc application server.
