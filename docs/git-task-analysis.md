# Phân Tích Git Theo Task

Module Git Intelligence giúp tìm commit theo task ID và tổng hợp impact.

## Match Task ID

Input `001` được normalize thành `TASK-001`.

Pattern mặc định hỗ trợ:

- `[TASK-001]`
- `TASK-001:`
- `TASK_001`
- `TASK 001`

Không search bare `001` không có boundary.

## Tìm Commit

Tool dùng GitPython:

```text
repo.iter_commits("--all")
```

Kết quả được sắp xếp theo thời gian tăng dần.

Metadata commit:

- Full SHA.
- Short SHA.
- Message.
- Author.
- Commit timestamp.
- Parent SHAs.
- Merge status.

## Diff Từng Commit

Nguyên tắc quan trọng:

```text
Không lấy một diff range lớn từ commit đầu tới commit cuối.
```

Thay vào đó:

```text
For every matching task commit:
    Diff parent trực tiếp -> task commit

Then:
    Aggregate only matching task commit diffs
```

Cách này tránh lẫn commit không thuộc task.

## Classification

Changed file được phân loại:

- `JAVA_SOURCE`
- `MYBATIS_XML`
- `SQL_SCRIPT`
- `TEST`
- `CONFIGURATION`
- `DOCUMENTATION`
- `OTHER`
- `BINARY`

## Chạy CLI

```powershell
python scripts\summarize_task_changes.py `
  --project-id order-system `
  --repository-path C:\work\order-system `
  --task-id 001
```

Output gồm commit, changed files, statistics, technical changes, database impact, test observations và warnings.
