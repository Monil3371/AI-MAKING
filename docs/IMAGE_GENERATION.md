# AI Image Generation

## User experience
- Prompt input with clear content rules.
- Supported style and aspect-ratio choices based on the selected provider.
- Generation progress and useful failure messages.
- Private image history with preview and download.
- Delete controls and storage usage display.

## Backend flow
1. Authenticate user and validate prompt/options.
2. Check image quota, plan restrictions, and credits before provider use.
3. Create a pending generation record with an idempotency key.
4. Call the configured ImageProvider adapter.
5. Store the result in private object storage; save provider/model metadata.
6. Mark success/failure and record actual usage/cost.
7. Return an authorized image URL or short-lived signed URL.

## Provider abstraction
Normalize prompt, style, aspect ratio, output format, and result metadata. Provider-specific parameters remain inside adapters. Never expose API keys or rely on client-reported cost.

## Safety and operations
Apply provider policy and input moderation where available. Set timeouts, retry only safe transient errors, cap output dimensions/size, and clean up orphaned files. Keep user images private by default.
