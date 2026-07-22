# Mô Hình Tri Thức

Knowledge Graph dùng node và edge có kiểu rõ ràng. Mỗi node/edge quan trọng cần có bằng chứng, độ tin cậy và trạng thái phân giải.

## Loại Node Chính

| Node | Ý nghĩa | Ví dụ ID |
| --- | --- | --- |
| `Project` | Ứng dụng hoặc sản phẩm | `project:order-system` |
| `Repository` | Repository thuộc project | `repository:order-system:backend` |
| `SourceFile` | File source/XML/SQL/test/requirement | `file:order-system:src/main/java/...` |
| `BuildFile` | File build như `pom.xml` | `build-file:order-system:pom.xml` |
| `ConfigurationFile` | File cấu hình ứng dụng | `config-file:order-system:src/main/resources/application.yml` |
| `RequirementDocument` | Tài liệu requirement gốc | `requirement-document:order-system:order-approval.md` |
| `JavaPackage` | Package Java | `package:order-system:com.company.order` |
| `JavaClass` / `Class` | Class Java | `class:order-system:com.company.order.OrderService` |
| `JavaInterface` / `Interface` | Interface Java | `interface:order-system:com.company.order.OrderMapper` |
| `JavaMethod` / `Method` | Method hoặc constructor | `method:order-system:com.company.order.OrderService#approveOrder(java.lang.Long)` |
| `JavaConstructor` | Constructor Java | `constructor:order-system:com.company.order.OrderService#OrderService(OrderMapper)` |
| `JavaParameter` | Parameter của method/constructor | `parameter:order-system:OrderService.approveOrder:id` |
| `JavaField` / `Field` | Field Java, gồm dependency injection | `field:order-system:com.company.order.OrderService#orderMapper` |
| `MethodInvocation` | Lệnh gọi method chưa hoặc đã phân giải một phần | `invocation:order-system:OrderService:orderMapper.updateOrderStatus:16` |
| `ObjectCreation` | Biểu thức tạo object | `object-creation:order-system:OrderDto:20` |
| `Endpoint` | Spring MVC endpoint | `endpoint:order-system:POST:/orders/{id}/approve` |
| `SpringBean` | Bean Spring | `bean:order-system:com.company.order.OrderService` |
| `SpringController` | Controller Spring | `controller:order-system:com.company.order.OrderController` |
| `SpringService` | Service Spring | `service:order-system:com.company.order.OrderService` |
| `SpringRepository` | Repository Spring | `spring-repository:order-system:com.company.order.OrderRepository` |
| `MyBatisMapper` | Mapper namespace/interface | `mapper:order-system:com.company.order.OrderMapper` |
| `MyBatisStatement` | Statement XML | `mybatis:order-system:com.company.order.OrderMapper:updateOrderStatus` |
| `MyBatisSqlFragment` | Fragment `<sql>` trong MyBatis | `mybatis-fragment:order-system:OrderMapper:baseColumns` |
| `MyBatisResultMap` | `resultMap` trong MyBatis | `mybatis-result-map:order-system:OrderMapper:OrderResultMap` |
| `DynamicSqlFragment` | Nhánh/tag dynamic SQL | `dynamic-sql:order-system:OrderMapper:updateOrderStatus:if:1` |
| `SqlStatement` | SQL normalized | `sql:order-system:com.company.order.OrderMapper:updateOrderStatus` |
| `SqlTableAlias` | Alias table trong SQL | `sql-alias:order-system:findOrders:o` |
| `SqlColumnReference` | Tham chiếu column trong SQL | `sql-column-ref:order-system:updateOrderStatus:TB_ORDER.APPROVAL_STATUS` |
| `DatabaseTable` / `Table` | Table DB | `table:order-system:ORDER_APP:TB_ORDER` |
| `DatabaseColumn` / `Column` | Column DB | `column:order-system:ORDER_APP:TB_ORDER:APPROVAL_STATUS` |
| `DatabaseView` | View DB | `view:order-system:ORDER_APP:VW_ORDER_STATUS` |
| `DatabaseProcedure` | Procedure DB | `procedure:order-system:ORDER_APP:PKG_ORDER.APPROVE_ORDER` |
| `DatabaseTrigger` | Trigger DB | `trigger:order-system:ORDER_APP:TRG_TB_ORDER_AU` |
| `DatabaseSequence` | Sequence DB | `sequence:order-system:ORDER_APP:SEQ_ORDER` |
| `DatabaseSynonym` | Synonym DB | `synonym:order-system:ORDER_APP:SYN_TB_ORDER` |
| `Requirement` | Requirement | `requirement:order-system:REQ-ORDER-015` |
| `BusinessFunction` | Chức năng nghiệp vụ | `business-function:order-system:approve-order` |
| `UseCase` | Use case | `use-case:order-system:approve-pending-order` |
| `Screen` | Màn hình/chức năng UI được requirement nhắc tới | `screen:order-system:ORDER_APPROVAL` |
| `AcceptanceCriterion` | Acceptance criterion | `criterion:order-system:REQ-ORDER-015:1` |
| `TestCase` | Test class/method | `test:order-system:OrderServiceTest.approvePendingOrder` |
| `TestSuite` | Test suite hoặc test class | `test-suite:order-system:OrderServiceTest` |
| `TestMethod` | Test method cụ thể | `test-method:order-system:OrderServiceTest#approvePendingOrder` |
| `GitCommit` | Commit | `commit:order-system:a24d1f90` |
| `GitBranch` | Branch Git | `branch:order-system:feature/TASK-001-order-approval` |
| `GitTag` | Tag Git | `tag:order-system:v1.2.0` |
| `Task` | Task nội bộ | `task:order-system:TASK-001` |

## Quan Hệ Chính

UI và MCP context hiển thị quan hệ bằng lời nói. Mã quan hệ nội bộ vẫn được giữ ổn định trong SQLite để traversal và idempotency không gãy.

| Cách hiển thị | Ý nghĩa |
| --- | --- |
| chứa | Project/repository/file chứa node con |
| khai báo | File hoặc class khai báo class/method/field |
| import | File Java import package hoặc type |
| kế thừa | Class/interface kế thừa class/interface khác |
| triển khai interface | Class implement interface |
| inject dependency | Bean/class inject bean/class khác |
| được xử lý bởi | Endpoint được xử lý bởi controller method |
| gọi method | Method gọi method khác |
| thực thi | Method/mapper thực thi MyBatis statement hoặc SQL |
| đọc dữ liệu từ | SQL đọc table/column |
| ghi dữ liệu vào | SQL ghi table/column |
| có cột | Table có column |
| tham chiếu | Requirement/SQL/code tham chiếu artifact khác |
| được hiện thực bởi | Requirement được hiện thực bởi endpoint/code/database artifact |
| được kiểm chứng bởi | Requirement được test xác minh |
| kiểm tra | Test kiểm tra endpoint/method/requirement |
| ảnh hưởng tới | Task/commit/thay đổi ảnh hưởng artifact khác |

## Evidence

Ví dụ evidence:

```json
{
  "source_file": "src/main/java/com/company/order/OrderController.java",
  "source_line": 42,
  "end_line": 50,
  "repository_commit": "2af39cd",
  "extractor": "jdk-java-analyzer-v1",
  "detail": "Method invocation resolved through injected field orderService"
}
```

## Độ Tin Cậy Và Trạng Thái Phân Giải

`confidence` là số từ `0.0` đến `1.0`.

`resolution` dùng một trong các giá trị:

- `EXACT`
- `HIGH`
- `MEDIUM`
- `LOW`
- `UNRESOLVED`

Quan hệ deterministic như endpoint được xử lý bởi controller method thường là `EXACT`. Quan hệ suy luận mơ hồ phải giảm confidence và ghi warning.
