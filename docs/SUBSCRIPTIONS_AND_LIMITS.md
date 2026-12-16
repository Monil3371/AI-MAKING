# Plans, Daily Limits, Credits, and Billing

## Design principles
- Enforce all quotas on the backend; frontend counters are informational only.
- Keep feature-specific daily quotas and a shared credit ledger so expensive features can be priced fairly.
- Check and reserve usage atomically before provider calls; settle actual usage afterward and release reservations on failure.
- Use idempotency keys to prevent duplicate charges on retries.
- Store timestamps in UTC and calculate daily windows using each user's configured timezone (initial default Asia/Kolkata).

## Illustrative plan matrix (not final pricing)
| Feature | Free | Pro | Premium |
|---|---:|---:|---:|
| Chat messages/day | 20 | 100 | 300 |
| PDF uploads/day | 2 | 10 | 30 |
| Notes generations/day | 5 | 30 | 100 |
| Image generations/day | 2 | 20 | 60 |
| Max PDF size | 10 MB | 30 MB | 50 MB |
| Private storage | 50 MB | 2 GB | 10 GB |

These are starting hypotheses for testing, not promises. Validate model costs, storage, abuse risk, and expected usage before launch. Plan prices are intentionally undecided.

## Billing lifecycle
- Start with Razorpay test mode.
- Create checkout/subscription requests on the server using server-owned plan IDs and prices.
- Verify checkout signatures server-side.
- Verify webhook signatures against the raw request body.
- Persist webhook event IDs and process each event idempotently.
- Update subscription status only from verified provider events or verified API responses.
- Support cancellation, renewal, expiry, failed payments, and payment history.
- Never trust a success redirect from the browser as proof of payment.

## Cost controls
Record provider, model, tokens/images, latency, and estimated cost. Add per-user and global spend alerts before public launch. Revisit quotas and pricing after real usage data.
