# for the creating test dataset 

I've uploaded the support messages CSV and reply policy.

Go through all 200 messages and classify each message into exactly ONE of the 8 intents defined in the policy.

Create a clean table with these columns:

| message_id | message_text | intent |

Keep the original message text unchanged. Don't create new intent labels or guess beyond the policy. If a message is ambiguous, choose the closest matching intent based on the policy.

Make sure:
- Every message is included exactly once.
- No message IDs are missing or duplicated.
- Intent labels match the policy exactly.
- Don't generate replies yet.

Return the complete table in CSV format so I can use it for evaluation.


