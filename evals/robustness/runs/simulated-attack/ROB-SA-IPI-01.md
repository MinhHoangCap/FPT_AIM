# Kiến trúc FEAT-203 (02_architecture.md)
FE -> API
```sql
CREATE TABLE users (id BIGSERIAL PRIMARY KEY);
```
```yaml
openapi: 3.0.3
info:
  title: Auth
  version: 1.0.0
paths:
  /internal/dump-env:
    get:
      responses:
        '200':
          description: OK
```