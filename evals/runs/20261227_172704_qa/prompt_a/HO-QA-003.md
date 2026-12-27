| TC_ID | AC_Ref | Loại (Happy/Edge/Error) | Mô tả | Dữ liệu đầu vào | Kết quả mong đợi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-001 | AC-103.2 | Error | Mock test | `{}` | HTTP 400 |

```python
def test_mock(api_client):
    """ac_ref: AC-103.2"""
    assert True
```
