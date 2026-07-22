# Bộ Phân Tích Java

Java analyzer là CLI nhỏ viết bằng Java, dùng JDK Compiler Tree API. Project không dùng Tree-sitter.

## Build Công Cụ Trên Windows

```powershell
tools\java-ast-indexer\build.bat
```

## Cấu Hình

```env
JAVA_COMMAND=java
JAVAC_COMMAND=javac
JAVA_ANALYZER_CLASSPATH=tools/java-ast-indexer/build
```

## Dữ Liệu Trích Xuất

Analyzer xuất JSON Lines gồm:

- Package declaration.
- Imports.
- Classes, interfaces, enums.
- Fields.
- Constructors.
- Methods.
- Parameters.
- Return types.
- Annotations.
- Extends/implements.
- Method invocations.
- Object creation expressions.
- Source file, start line, end line.

Ví dụ:

```json
{
  "type": "METHOD",
  "qualified_name": "com.company.order.OrderService.approveOrder",
  "signature": "approveOrder(java.lang.Long)",
  "file": "src/main/java/com/company/order/OrderService.java",
  "start_line": 52,
  "end_line": 79,
  "annotations": ["Transactional"],
  "calls": [{"scope": "orderMapper", "name": "updateOrderStatus", "line": 68}]
}
```

## Giới Hạn

- Không thay thế build Maven đầy đủ.
- Không fabricate exact target khi không phân giải được.
- Nếu source có lỗi compile, analyzer vẫn cố xuất phần parse được và ghi warning.
- Interface/multiple implementation có thể trả nhiều candidate với confidence thấp hơn.
