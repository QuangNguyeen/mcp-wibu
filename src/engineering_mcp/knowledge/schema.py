"""Canonical Knowledge Graph schema definitions.

This module is the stable contract between deterministic indexers, graph
persistence, MCP tools, and AI/MCP clients that consume graph context.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


KNOWLEDGE_SCHEMA_VERSION = "2026-07-graph-schema-v1"

EDGE_DISPLAY_TEXT: dict[str, str] = {
    "CONTAINS": "chứa",
    "DECLARES": "khai báo",
    "IMPORTS": "import",
    "EXTENDS": "kế thừa",
    "IMPLEMENTS": "triển khai interface",
    "ANNOTATED_WITH": "được gắn annotation",
    "INJECTS": "inject dependency",
    "CALLS": "gọi method",
    "HANDLED_BY": "được xử lý bởi",
    "USES": "sử dụng",
    "EXECUTES": "thực thi",
    "READS_FROM": "đọc dữ liệu từ",
    "WRITES_TO": "ghi dữ liệu vào",
    "REFERENCES": "tham chiếu",
    "MAPS_TO": "map tới",
    "IMPLEMENTED_BY": "được hiện thực bởi",
    "VERIFIED_BY": "được kiểm chứng bởi",
    "TESTS": "kiểm tra",
    "DEPENDS_ON": "phụ thuộc vào",
    "CHANGED_IN": "bị thay đổi trong commit",
    "BELONGS_TO_TASK": "thuộc task",
    "HAS_COMMIT": "có commit",
    "CHANGED": "thay đổi",
    "AFFECTS": "ảnh hưởng tới",
    "HAS_COLUMN": "có cột",
    "HAS_INDEX": "có index",
    "HAS_CONSTRAINT": "có ràng buộc",
}


@dataclass(frozen=True, slots=True)
class NodeTypeDefinition:
    label: str
    description: str
    id_prefix: str
    required_properties: tuple[str, ...] = ("id", "projectId")
    optional_properties: tuple[str, ...] = ()
    secondary_labels: tuple[str, ...] = ()
    evidence_required: bool = True
    examples: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class EdgeTypeDefinition:
    relationship_type: str
    description: str
    source_labels: tuple[str, ...]
    target_labels: tuple[str, ...]
    required_properties: tuple[str, ...] = ()
    optional_properties: tuple[str, ...] = ("confidence", "resolution", "extractor")
    evidence_required: bool = True
    deterministic: bool = True
    examples: tuple[str, ...] = ()
    display_text: str | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["display_text"] = self.display_text or EDGE_DISPLAY_TEXT.get(
            self.relationship_type,
            self.relationship_type.replace("_", " ").lower(),
        )
        return data


NODE_TYPES: tuple[NodeTypeDefinition, ...] = (
    NodeTypeDefinition(
        label="Project",
        description="Logical product or application being analyzed.",
        id_prefix="project:",
        required_properties=("id", "name"),
        optional_properties=("description", "owner", "environment"),
        evidence_required=False,
        examples=("project:order-system",),
    ),
    NodeTypeDefinition(
        label="Repository",
        description="Version-controlled repository that belongs to a project.",
        id_prefix="repository:",
        optional_properties=("name", "path", "branch", "remoteUrl", "lastIndexedCommit"),
        evidence_required=False,
        examples=("repository:order-system:backend",),
    ),
    NodeTypeDefinition(
        label="Module",
        description="Build or source module inside a repository.",
        id_prefix="module:",
        optional_properties=("name", "path", "buildTool"),
        examples=("module:order-system:backend:order-api",),
    ),
    NodeTypeDefinition(
        label="SourceFile",
        description="Indexed source, XML, SQL, requirement, or test file.",
        id_prefix="file:",
        optional_properties=("path", "language", "contentHash", "lastIndexedCommit"),
        evidence_required=False,
        examples=("file:order-system:src/main/java/com/company/order/OrderService.java",),
    ),
    NodeTypeDefinition(
        label="BuildFile",
        description="Maven, Gradle, or other build descriptor file.",
        id_prefix="build-file:",
        optional_properties=("path", "buildTool", "packaging", "modules"),
        secondary_labels=("SourceFile",),
        evidence_required=False,
        examples=("build-file:order-system:pom.xml",),
    ),
    NodeTypeDefinition(
        label="ConfigurationFile",
        description="Application, Spring, MyBatis, or runtime configuration file.",
        id_prefix="config-file:",
        optional_properties=("path", "format", "profile", "keys"),
        secondary_labels=("SourceFile",),
        evidence_required=False,
        examples=("config-file:order-system:src/main/resources/application.yml",),
    ),
    NodeTypeDefinition(
        label="RequirementDocument",
        description="Source requirement document that contains requirements, rules, and acceptance criteria.",
        id_prefix="requirement-document:",
        optional_properties=("name", "path", "documentType", "sectionCount"),
        evidence_required=False,
        examples=("requirement-document:order-system:order-approval.md",),
    ),
    NodeTypeDefinition(
        label="JavaPackage",
        description="Java package declaration.",
        id_prefix="package:",
        optional_properties=("name",),
        examples=("package:order-system:com.company.order",),
    ),
    NodeTypeDefinition(
        label="JavaClass",
        description="Java class declaration.",
        id_prefix="class:",
        optional_properties=("name", "qualifiedName", "kind", "sourceFile", "startLine", "endLine", "annotations"),
        secondary_labels=("Class", "Symbol"),
        examples=("class:order-system:com.company.order.OrderService",),
    ),
    NodeTypeDefinition(
        label="JavaInterface",
        description="Java interface declaration.",
        id_prefix="interface:",
        optional_properties=("name", "qualifiedName", "kind", "sourceFile", "startLine", "endLine", "annotations"),
        secondary_labels=("Interface", "Symbol"),
        examples=("interface:order-system:com.company.order.OrderMapper",),
    ),
    NodeTypeDefinition(
        label="JavaEnum",
        description="Java enum declaration.",
        id_prefix="enum:",
        optional_properties=("name", "qualifiedName", "sourceFile", "startLine", "endLine", "annotations"),
        secondary_labels=("Enum", "Symbol"),
        examples=("enum:order-system:com.company.order.OrderStatus",),
    ),
    NodeTypeDefinition(
        label="JavaMethod",
        description="Java method or constructor declaration.",
        id_prefix="method:",
        optional_properties=(
            "name",
            "qualifiedName",
            "signature",
            "returnType",
            "parameters",
            "sourceFile",
            "startLine",
            "endLine",
            "annotations",
        ),
        secondary_labels=("Method", "Symbol"),
        examples=("method:order-system:com.company.order.OrderService#approveOrder(java.lang.Long)",),
    ),
    NodeTypeDefinition(
        label="JavaConstructor",
        description="Java constructor declaration.",
        id_prefix="constructor:",
        optional_properties=("name", "qualifiedName", "signature", "parameters", "sourceFile", "startLine", "endLine", "annotations"),
        secondary_labels=("Method", "Symbol"),
        examples=("constructor:order-system:com.company.order.OrderService#OrderService(OrderMapper)",),
    ),
    NodeTypeDefinition(
        label="JavaParameter",
        description="Method or constructor parameter.",
        id_prefix="parameter:",
        optional_properties=("name", "type", "ownerMethod", "ordinal", "annotations"),
        secondary_labels=("Symbol",),
        examples=("parameter:order-system:com.company.order.OrderService#approveOrder(java.lang.Long):id",),
    ),
    NodeTypeDefinition(
        label="JavaField",
        description="Java field declaration, including injected dependencies.",
        id_prefix="field:",
        optional_properties=("name", "type", "sourceFile", "startLine", "endLine", "annotations"),
        secondary_labels=("Field", "Symbol"),
        examples=("field:order-system:com.company.order.OrderService#orderMapper",),
    ),
    NodeTypeDefinition(
        label="MethodInvocation",
        description="Unresolved or partially resolved method invocation expression.",
        id_prefix="invocation:",
        optional_properties=("ownerMethod", "scope", "name", "raw", "sourceFile", "sourceLine", "resolution"),
        examples=("invocation:order-system:OrderService.approveOrder:orderMapper.updateOrderStatus:16",),
    ),
    NodeTypeDefinition(
        label="ObjectCreation",
        description="Java object creation expression.",
        id_prefix="object-creation:",
        optional_properties=("ownerMethod", "type", "raw", "sourceFile", "sourceLine"),
        examples=("object-creation:order-system:OrderService.approveOrder:OrderDto:20",),
    ),
    NodeTypeDefinition(
        label="Annotation",
        description="Java or Spring annotation referenced by code symbols.",
        id_prefix="annotation:",
        optional_properties=("name", "qualifiedName", "raw", "attributes"),
        secondary_labels=("Symbol",),
        examples=("annotation:order-system:org.springframework.web.bind.annotation.PostMapping",),
    ),
    NodeTypeDefinition(
        label="Endpoint",
        description="Spring MVC endpoint mapped from controller annotations.",
        id_prefix="endpoint:",
        optional_properties=("httpMethod", "path", "name", "sourceFile", "sourceLine"),
        secondary_labels=("Symbol",),
        examples=("endpoint:order-system:POST:/orders/{id}/approve",),
    ),
    NodeTypeDefinition(
        label="SpringBean",
        description="Spring component, service, repository, controller, or configuration bean.",
        id_prefix="bean:",
        optional_properties=("name", "beanType", "qualifiedName", "annotations"),
        secondary_labels=("Symbol",),
        examples=("bean:order-system:com.company.order.OrderService",),
    ),
    NodeTypeDefinition(
        label="SpringController",
        description="Spring controller class or bean.",
        id_prefix="controller:",
        optional_properties=("name", "qualifiedName", "basePath", "annotations"),
        secondary_labels=("SpringBean", "JavaClass", "Class", "Symbol"),
        examples=("controller:order-system:com.company.order.OrderController",),
    ),
    NodeTypeDefinition(
        label="SpringService",
        description="Spring service class or bean.",
        id_prefix="service:",
        optional_properties=("name", "qualifiedName", "transactional", "annotations"),
        secondary_labels=("SpringBean", "JavaClass", "Class", "Symbol"),
        examples=("service:order-system:com.company.order.OrderService",),
    ),
    NodeTypeDefinition(
        label="SpringRepository",
        description="Spring repository class or bean.",
        id_prefix="spring-repository:",
        optional_properties=("name", "qualifiedName", "annotations"),
        secondary_labels=("SpringBean", "JavaClass", "Class", "Symbol"),
        examples=("spring-repository:order-system:com.company.order.OrderRepository",),
    ),
    NodeTypeDefinition(
        label="MyBatisMapper",
        description="MyBatis mapper namespace or mapper interface.",
        id_prefix="mapper:",
        optional_properties=("namespace", "interfaceName", "sourceFile"),
        secondary_labels=("Symbol",),
        examples=("mapper:order-system:com.company.order.OrderMapper",),
    ),
    NodeTypeDefinition(
        label="MyBatisStatement",
        description="MyBatis select, insert, update, or delete statement from XML.",
        id_prefix="mybatis:",
        optional_properties=("namespace", "name", "statementType", "dynamic", "parseStatus", "sourceFile", "startLine", "endLine"),
        secondary_labels=("Symbol",),
        examples=("mybatis:order-system:com.company.order.OrderMapper:updateOrderStatus",),
    ),
    NodeTypeDefinition(
        label="MyBatisSqlFragment",
        description="Reusable MyBatis <sql> fragment.",
        id_prefix="mybatis-fragment:",
        optional_properties=("namespace", "fragmentId", "dynamic", "sourceFile", "startLine", "endLine"),
        secondary_labels=("Symbol",),
        examples=("mybatis-fragment:order-system:com.company.order.OrderMapper:baseColumns",),
    ),
    NodeTypeDefinition(
        label="MyBatisResultMap",
        description="MyBatis resultMap definition.",
        id_prefix="mybatis-result-map:",
        optional_properties=("namespace", "resultMapId", "type", "sourceFile", "startLine", "endLine"),
        secondary_labels=("Symbol",),
        examples=("mybatis-result-map:order-system:com.company.order.OrderMapper:OrderResultMap",),
    ),
    NodeTypeDefinition(
        label="DynamicSqlFragment",
        description="Dynamic SQL branch or tag from MyBatis normalization.",
        id_prefix="dynamic-sql:",
        optional_properties=("namespace", "statementId", "tag", "condition", "sourceFile", "sourceLine"),
        examples=("dynamic-sql:order-system:OrderMapper:updateOrderStatus:if:1",),
    ),
    NodeTypeDefinition(
        label="SqlStatement",
        description="Normalized SQL statement and conservative lineage result.",
        id_prefix="sql:",
        optional_properties=("namespace", "name", "statementType", "parseStatus", "confidence"),
        secondary_labels=("Symbol",),
        examples=("sql:order-system:com.company.order.OrderMapper:updateOrderStatus",),
    ),
    NodeTypeDefinition(
        label="SqlTableAlias",
        description="Table alias discovered in SQL lineage.",
        id_prefix="sql-alias:",
        optional_properties=("statementId", "alias", "table", "sourceLine"),
        examples=("sql-alias:order-system:OrderMapper.findOrders:o",),
    ),
    NodeTypeDefinition(
        label="SqlColumnReference",
        description="Column reference discovered in SQL lineage.",
        id_prefix="sql-column-ref:",
        optional_properties=("statementId", "table", "column", "access", "sourceLine"),
        secondary_labels=("Symbol",),
        examples=("sql-column-ref:order-system:updateOrderStatus:TB_ORDER.APPROVAL_STATUS",),
    ),
    NodeTypeDefinition(
        label="Database",
        description="Database instance or logical database source.",
        id_prefix="database:",
        optional_properties=("name", "vendor"),
        evidence_required=False,
        examples=("database:order-system:TIBERO-ORDER",),
    ),
    NodeTypeDefinition(
        label="DatabaseSchema",
        description="Database schema or owner.",
        id_prefix="schema:",
        optional_properties=("name", "database"),
        secondary_labels=("Schema",),
        examples=("schema:order-system:ORDER_APP",),
    ),
    NodeTypeDefinition(
        label="DatabaseTable",
        description="Database table or view referenced by SQL or metadata sync.",
        id_prefix="table:",
        optional_properties=("schema", "name", "tableType", "comment"),
        secondary_labels=("Table", "Symbol"),
        examples=("table:order-system:ORDER_APP:TB_ORDER",),
    ),
    NodeTypeDefinition(
        label="DatabaseColumn",
        description="Database column referenced by SQL or metadata sync.",
        id_prefix="column:",
        optional_properties=("schema", "table", "name", "dataType", "nullable", "comment"),
        secondary_labels=("Column", "Symbol"),
        examples=("column:order-system:ORDER_APP:TB_ORDER:APPROVAL_STATUS",),
    ),
    NodeTypeDefinition(
        label="DatabaseIndex",
        description="Database index metadata.",
        id_prefix="index:",
        optional_properties=("schema", "table", "name", "unique"),
        examples=("index:order-system:ORDER_APP:TB_ORDER:IDX_TB_ORDER_01",),
    ),
    NodeTypeDefinition(
        label="DatabaseConstraint",
        description="Database primary key, foreign key, unique, or check constraint metadata.",
        id_prefix="constraint:",
        optional_properties=("schema", "table", "name", "constraintType"),
        examples=("constraint:order-system:ORDER_APP:TB_ORDER:PK_TB_ORDER",),
    ),
    NodeTypeDefinition(
        label="DatabaseView",
        description="Database view metadata.",
        id_prefix="view:",
        optional_properties=("schema", "name", "comment"),
        secondary_labels=("Table", "Symbol"),
        examples=("view:order-system:ORDER_APP:VW_ORDER_STATUS",),
    ),
    NodeTypeDefinition(
        label="DatabaseProcedure",
        description="Database procedure metadata.",
        id_prefix="procedure:",
        optional_properties=("schema", "name", "packageName", "comment"),
        secondary_labels=("Symbol",),
        examples=("procedure:order-system:ORDER_APP:PKG_ORDER.APPROVE_ORDER",),
    ),
    NodeTypeDefinition(
        label="DatabaseTrigger",
        description="Database trigger metadata.",
        id_prefix="trigger:",
        optional_properties=("schema", "name", "table", "event", "enabled"),
        secondary_labels=("Symbol",),
        examples=("trigger:order-system:ORDER_APP:TRG_TB_ORDER_AU",),
    ),
    NodeTypeDefinition(
        label="DatabaseSequence",
        description="Database sequence metadata.",
        id_prefix="sequence:",
        optional_properties=("schema", "name", "minValue", "maxValue", "incrementBy"),
        examples=("sequence:order-system:ORDER_APP:SEQ_ORDER",),
    ),
    NodeTypeDefinition(
        label="DatabaseSynonym",
        description="Database synonym metadata.",
        id_prefix="synonym:",
        optional_properties=("schema", "name", "targetSchema", "targetName"),
        examples=("synonym:order-system:ORDER_APP:SYN_TB_ORDER",),
    ),
    NodeTypeDefinition(
        label="Requirement",
        description="Software requirement extracted from requirement documents.",
        id_prefix="requirement:",
        optional_properties=("requirementId", "title", "text", "documentName", "section", "page", "confidence"),
        secondary_labels=("Symbol",),
        examples=("requirement:order-system:REQ-ORDER-015",),
    ),
    NodeTypeDefinition(
        label="BusinessFunction",
        description="Business function inferred or extracted from requirements and implementation flows.",
        id_prefix="business-function:",
        optional_properties=("name", "description", "confidence"),
        secondary_labels=("Symbol",),
        examples=("business-function:order-system:approve-order",),
    ),
    NodeTypeDefinition(
        label="UseCase",
        description="Use case extracted from requirement documents.",
        id_prefix="use-case:",
        optional_properties=("name", "actor", "mainFlow", "alternativeFlow", "confidence"),
        secondary_labels=("Symbol",),
        examples=("use-case:order-system:approve-pending-order",),
    ),
    NodeTypeDefinition(
        label="Screen",
        description="Screen, page, or UI function referenced by requirements.",
        id_prefix="screen:",
        optional_properties=("name", "screenId", "description", "documentName"),
        secondary_labels=("Symbol",),
        examples=("screen:order-system:ORDER_APPROVAL",),
    ),
    NodeTypeDefinition(
        label="BusinessRule",
        description="Business rule extracted from requirement or specification text.",
        id_prefix="business-rule:",
        optional_properties=("name", "text", "documentName", "section", "confidence"),
        examples=("business-rule:order-system:REQ-ORDER-015:1",),
    ),
    NodeTypeDefinition(
        label="AcceptanceCriterion",
        description="Acceptance criterion belonging to a requirement.",
        id_prefix="criterion:",
        optional_properties=("name", "text", "ordinal", "confidence"),
        secondary_labels=("Symbol",),
        examples=("criterion:order-system:REQ-ORDER-015:1",),
    ),
    NodeTypeDefinition(
        label="TestCase",
        description="Unit, integration, or acceptance test discovered from source or reports.",
        id_prefix="test:",
        optional_properties=("name", "qualifiedName", "testType", "sourceFile", "startLine", "endLine"),
        secondary_labels=("Symbol",),
        examples=("test:order-system:com.company.order.OrderServiceTest#approvePendingOrder",),
    ),
    NodeTypeDefinition(
        label="TestSuite",
        description="Test class, suite, or test module.",
        id_prefix="test-suite:",
        optional_properties=("name", "qualifiedName", "testType", "sourceFile"),
        secondary_labels=("Symbol",),
        examples=("test-suite:order-system:com.company.order.OrderServiceTest",),
    ),
    NodeTypeDefinition(
        label="TestMethod",
        description="Individual test method discovered in source.",
        id_prefix="test-method:",
        optional_properties=("name", "qualifiedName", "testType", "sourceFile", "startLine", "endLine"),
        secondary_labels=("TestCase", "Symbol"),
        examples=("test-method:order-system:com.company.order.OrderServiceTest#approvePendingOrder",),
    ),
    NodeTypeDefinition(
        label="GitCommit",
        description="Git commit metadata associated with a repository or task.",
        id_prefix="commit:",
        optional_properties=("sha", "shortSha", "message", "author", "committedAt", "isMerge"),
        examples=("commit:order-system:a24d1f90",),
    ),
    NodeTypeDefinition(
        label="GitChangedFile",
        description="File-level change detected in a task commit diff.",
        id_prefix="changed-file:",
        optional_properties=("path", "oldPath", "changeType", "fileType", "insertions", "deletions", "binary"),
        examples=("changed-file:order-system:a24d1f90:src/main/java/com/company/order/OrderService.java",),
    ),
    NodeTypeDefinition(
        label="GitBranch",
        description="Git branch associated with indexed commits or tasks.",
        id_prefix="branch:",
        optional_properties=("name", "headCommit", "remote"),
        examples=("branch:order-system:feature/TASK-001-order-approval",),
    ),
    NodeTypeDefinition(
        label="GitTag",
        description="Git tag associated with release or task analysis.",
        id_prefix="tag:",
        optional_properties=("name", "targetCommit", "message"),
        examples=("tag:order-system:v1.2.0",),
    ),
    NodeTypeDefinition(
        label="Task",
        description="Internal task, ticket, or work item identifier.",
        id_prefix="task:",
        optional_properties=("taskId", "normalizedTaskId", "title", "status"),
        evidence_required=False,
        examples=("task:order-system:TASK-001",),
    ),
    NodeTypeDefinition(
        label="TaskChangeSummary",
        description="Cached structured summary for task-related commits and impact.",
        id_prefix="task-summary:",
        optional_properties=("taskId", "summaryVersion", "generatedAt", "summaryMode"),
        examples=("task-summary:order-system:TASK-001:latest",),
    ),
)


EDGE_TYPES: tuple[EdgeTypeDefinition, ...] = (
    EdgeTypeDefinition("CONTAINS", "Ownership or containment.", ("Project", "Repository", "Module", "Database", "DatabaseSchema", "Requirement"), ("Repository", "Module", "SourceFile", "DatabaseSchema", "DatabaseTable", "AcceptanceCriterion", "BusinessRule")),
    EdgeTypeDefinition("DECLARES", "A file, class, or interface declares a code symbol.", ("SourceFile", "JavaClass", "JavaInterface", "JavaEnum"), ("JavaClass", "JavaInterface", "JavaEnum", "JavaMethod", "JavaField")),
    EdgeTypeDefinition("IMPORTS", "A Java file imports a package or type.", ("SourceFile", "JavaClass", "JavaInterface"), ("JavaPackage", "JavaClass", "JavaInterface")),
    EdgeTypeDefinition("EXTENDS", "Java inheritance relationship.", ("JavaClass", "JavaInterface"), ("JavaClass", "JavaInterface"), examples=("JavaClass -> EXTENDS -> JavaClass",)),
    EdgeTypeDefinition("IMPLEMENTS", "A Java class implements an interface.", ("JavaClass",), ("JavaInterface",), examples=("OrderMapperImpl -> IMPLEMENTS -> OrderMapper",)),
    EdgeTypeDefinition("ANNOTATED_WITH", "Code symbol has an annotation represented as metadata or a node.", ("JavaClass", "JavaInterface", "JavaMethod", "JavaField"), ("Annotation",), deterministic=True),
    EdgeTypeDefinition("INJECTS", "Spring dependency injection from one bean/class to another.", ("JavaClass", "SpringBean"), ("JavaClass", "JavaInterface", "SpringBean"), examples=("OrderController -> INJECTS -> OrderService",)),
    EdgeTypeDefinition("CALLS", "Method invocation resolved by deterministic call resolver.", ("JavaMethod",), ("JavaMethod",), examples=("OrderController#approve -> CALLS -> OrderService#approveOrder",)),
    EdgeTypeDefinition("HANDLED_BY", "Endpoint is handled by a controller method.", ("Endpoint",), ("JavaMethod",), examples=("POST /orders/{id}/approve -> HANDLED_BY -> OrderController#approve",)),
    EdgeTypeDefinition("USES", "General usage when a more specific edge is unavailable.", ("JavaClass", "JavaMethod", "Endpoint", "Requirement"), ("JavaClass", "JavaMethod", "SqlStatement", "DatabaseTable", "DatabaseColumn")),
    EdgeTypeDefinition("EXECUTES", "Code or mapper statement executes a mapper or SQL statement.", ("JavaMethod", "MyBatisStatement"), ("MyBatisStatement", "SqlStatement"), examples=("OrderMapper#updateOrderStatus -> EXECUTES -> MyBatisStatement",)),
    EdgeTypeDefinition("READS_FROM", "SQL statement reads a table or column.", ("SqlStatement",), ("DatabaseTable", "DatabaseColumn"), examples=("SqlStatement -> READS_FROM -> TB_ORDER.ORDER_ID",)),
    EdgeTypeDefinition("WRITES_TO", "SQL statement writes a table or column.", ("SqlStatement",), ("DatabaseTable", "DatabaseColumn"), examples=("SqlStatement -> WRITES_TO -> TB_ORDER.APPROVAL_STATUS",)),
    EdgeTypeDefinition("REFERENCES", "SQL, requirement, or code references a table, column, endpoint, or symbol.", ("SqlStatement", "Requirement", "AcceptanceCriterion", "JavaMethod"), ("DatabaseTable", "DatabaseColumn", "Endpoint", "JavaMethod")),
    EdgeTypeDefinition("MAPS_TO", "Mapper namespace or method maps to MyBatis XML statement.", ("MyBatisMapper", "JavaMethod", "JavaInterface"), ("MyBatisStatement",)),
    EdgeTypeDefinition("IMPLEMENTED_BY", "Requirement or acceptance criterion is implemented by code, endpoint, SQL, or database artifact.", ("Requirement", "AcceptanceCriterion", "BusinessRule"), ("Endpoint", "JavaClass", "JavaMethod", "MyBatisStatement", "SqlStatement", "DatabaseTable", "DatabaseColumn"), deterministic=False),
    EdgeTypeDefinition("VERIFIED_BY", "Requirement or acceptance criterion is verified by a test case.", ("Requirement", "AcceptanceCriterion", "BusinessRule"), ("TestCase",), deterministic=False),
    EdgeTypeDefinition("TESTS", "Test case exercises code, endpoint, mapper, SQL, table, or requirement.", ("TestCase",), ("Endpoint", "JavaClass", "JavaMethod", "MyBatisStatement", "SqlStatement", "DatabaseTable", "DatabaseColumn", "Requirement")),
    EdgeTypeDefinition("DEPENDS_ON", "Dependency that is neither direct call nor injection.", ("Module", "JavaClass", "JavaMethod", "SqlStatement"), ("Module", "JavaClass", "JavaMethod", "DatabaseTable")),
    EdgeTypeDefinition("CHANGED_IN", "Artifact was changed in a Git commit.", ("SourceFile", "JavaClass", "JavaMethod", "MyBatisStatement", "SqlStatement", "DatabaseTable", "DatabaseColumn", "TestCase"), ("GitCommit",)),
    EdgeTypeDefinition("BELONGS_TO_TASK", "Commit or summary belongs to a task.", ("GitCommit", "TaskChangeSummary"), ("Task",)),
    EdgeTypeDefinition("HAS_COMMIT", "Task has a matching Git commit.", ("Task",), ("GitCommit",), examples=("TASK-001 -> HAS_COMMIT -> a24d1f90",)),
    EdgeTypeDefinition("CHANGED", "Commit changed a file or artifact.", ("GitCommit",), ("GitChangedFile", "SourceFile", "JavaClass", "JavaMethod", "MyBatisStatement", "SqlStatement", "DatabaseTable", "DatabaseColumn", "TestCase")),
    EdgeTypeDefinition("AFFECTS", "Impact-analysis relationship from a change source to a possibly affected artifact.", ("Task", "GitCommit", "GitChangedFile", "JavaMethod", "SqlStatement", "DatabaseTable", "DatabaseColumn"), ("Endpoint", "JavaMethod", "MyBatisStatement", "SqlStatement", "DatabaseTable", "DatabaseColumn", "Requirement", "TestCase"), deterministic=False),
    EdgeTypeDefinition("HAS_COLUMN", "Database table has a column.", ("DatabaseTable", "Table"), ("DatabaseColumn", "Column"), examples=("TB_ORDER -> HAS_COLUMN -> APPROVAL_STATUS",)),
    EdgeTypeDefinition("HAS_INDEX", "Database table has an index.", ("DatabaseTable", "Table"), ("DatabaseIndex",)),
    EdgeTypeDefinition("HAS_CONSTRAINT", "Database table has a database constraint.", ("DatabaseTable", "Table"), ("DatabaseConstraint",)),
)


def get_knowledge_schema() -> dict[str, Any]:
    return {
        "schema_version": KNOWLEDGE_SCHEMA_VERSION,
        "node_types": [definition.to_dict() for definition in NODE_TYPES],
        "edge_types": [definition.to_dict() for definition in EDGE_TYPES],
        "rules": {
            "stable_ids_required": True,
            "merge_writes_required": True,
            "evidence_required_for_important_results": True,
            "confidence_required_for_ambiguous_or_inferred_relationships": True,
            "ai_generated_relationship_max_confidence": 0.7,
            "raw_source_files_are_not_stored_in_graph": True,
        },
    }


def get_node_type_labels() -> tuple[str, ...]:
    return tuple(definition.label for definition in NODE_TYPES)


def get_edge_type_names() -> tuple[str, ...]:
    return tuple(definition.relationship_type for definition in EDGE_TYPES)
