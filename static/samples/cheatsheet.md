# Full-Stack Developer Architecture Cheat Sheet

A quick-reference guide for system design, database indexing, and API status codes.

---

## HTTP Status Codes Quick Reference

| Code | Status | Meaning | Recommended Action |
| :---: | :--- | :--- | :--- |
| **200** | `OK` | Request succeeded | Return payload |
| **201** | `Created` | Resource created | Return URI in Location header |
| **204** | `No Content` | Success without body | Close response |
| **400** | `Bad Request` | Malformed syntax / validation | Return detailed error map |
| **401** | `Unauthorized` | Authentication missing or expired | Prompt re-login / refresh token |
| **403** | `Forbidden` | Authenticated but lacks permissions | Deny access with RBAC hint |
| **404** | `Not Found` | Resource does not exist | Verify endpoint path and ID |
| **429** | `Too Many Requests`| Rate limit exceeded | Return `Retry-After` header |
| **500** | `Internal Error` | Unhandled server exception | Log trace & alert on-call SRE |
| **503** | `Unavailable` | Service overloaded or maintaining | Failover to backup region |

---

## Database Indexing Strategies

> [!TIP]
> Always place equality columns first, then range columns in composite B-Tree indexes. (The ESR Rule: Equality, Sort, Range).

```sql
-- High-throughput composite index example
CREATE INDEX idx_orders_customer_status_created 
ON orders (customer_id, status, created_at DESC)
WHERE status IN ('pending', 'processing');

-- Query leveraging the index
SELECT order_id, total_amount, created_at 
FROM orders 
WHERE customer_id = 42 
  AND status = 'pending' 
ORDER BY created_at DESC 
LIMIT 20;
```

---

## Docker Quick Reference

```bash
# Clean unused containers, networks, and untagged images
docker system prune -af --volumes

# Multi-stage build inspection
docker buildx build --platform linux/amd64,linux/arm64 -t app:latest .
```

- [x] Memory limit checked
- [x] Non-root user specified in Dockerfile
- [x] Healthcheck endpoint verified
- [ ] TLS certificate renewal cron configured
