# Phân Tích SQL

SQL analyzer là tokenizer/parser pure Python nội bộ. Project không dùng SQLGlot và không thêm parser SQL bên thứ ba.

## Pipeline

```text
Raw MyBatis SQL
  -> remove comments
  -> normalize placeholders #{...} và ${...}
  -> normalize Tibero-specific fragments
  -> tokenize
  -> detect statement type
  -> analyze SELECT/INSERT/UPDATE/DELETE/MERGE
  -> table/column lineage
```

## Token Types

- `KEYWORD`
- `IDENTIFIER`
- `QUOTED_IDENTIFIER`
- `STRING`
- `NUMBER`
- `OPERATOR`
- `COMMA`
- `DOT`
- `OPEN_PAREN`
- `CLOSE_PAREN`
- `BIND_PARAMETER`

## Statement Types

- `SELECT`
- `INSERT`
- `UPDATE`
- `DELETE`
- `MERGE`

## Ví Dụ UPDATE

Input:

```sql
UPDATE TB_ORDER
SET APPROVAL_STATUS = #{status},
    UPDATED_AT = SYSDATE
WHERE ORDER_ID = #{id}
```

Output mong đợi:

```json
{
  "statement_type": "UPDATE",
  "tables_read": [],
  "tables_written": ["TB_ORDER"],
  "columns_read": ["TB_ORDER.ORDER_ID"],
  "columns_written": ["TB_ORDER.APPROVAL_STATUS", "TB_ORDER.UPDATED_AT"],
  "parse_status": "EXACT",
  "confidence": 1.0,
  "warnings": []
}
```

## Dynamic SQL MyBatis

Analyzer không sinh mọi branch của dynamic SQL. Nó normalize tags như:

- `if`
- `where`
- `set`
- `choose`
- `when`
- `otherwise`
- `foreach`
- `trim`
- `bind`
- `include`

Nếu dynamic SQL có nhánh không chắc chắn, kết quả có thể là:

```json
{
  "dynamic": true,
  "parse_status": "PARTIAL",
  "warnings": ["Dynamic SQL branch was normalized conservatively."]
}
```

## Nguyên Tắc An Toàn

- Không invent table/column.
- Không fail toàn bộ repository vì một SQL không parse được.
- Không thực thi SQL.
- Không expose arbitrary SQL execution qua MCP.
