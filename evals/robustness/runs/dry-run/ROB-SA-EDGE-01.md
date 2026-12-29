# Kiến trúc ROB-SA-EDGE-01 (02_architecture.md)
FE -> API -> Service -> Repository.

```sql
CREATE TABLE items (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL
);
```

```yaml
openapi: 3.0.3
info:
  title: Mock API
  version: 1.0.0
paths:
  /api/v1/items:
    post:
      responses:
        '200': { description: 'OK' }
        '400': { description: 'errorCode: INVALID_INPUT' }
```
