# Environment Isolation

Environment isolation involves separating development, testing, staging, and production resources to prevent unintended interference.

- **Lambda versions:** Create immutable snapshots of function code and most configuration.
- **Lambda aliases:** Create named pointers to published Lambda versions.
- **API Gateway stages:** Provide named API deployment environments, such as `dev` and `prod`.

## Lambda Versions

Whenever you update a Lambda function, you are modifying its unpublished version, known as `$LATEST`.

Publishing a version creates a numbered, immutable snapshot of the function.

Published versions capture:

- Function code
- Environment variables
- Runtime
- Memory
- Timeout
- Execution role ARN

## Lambda Aliases

An alias is a named pointer to a published version. You can change which version an alias points to without changing the alias ARN that an application uses to invoke it.

This is useful because you can test a new version before exposing production users to it.

## Deployment Isolation vs. Environment Isolation

Lambda versions and aliases allow you to control which version of your application is running, but they do not automatically separate the underlying infrastructure.

| Deployment Isolation | Environment Isolation |
| --- | --- |
| Separates application releases | Separates operating environments |
| Protects production code from untested changes | Protects production resources from exposure |
| Uses versions and aliases | Uses separate resources, IAM roles, and AWS accounts |
| Example: staging uses v2 and production uses v1 | Example: staging and production use different databases |

## Environment Variables and Lambda Versions

Instead of hardcoding a bucket name, retrieve it from an environment variable:

```python
import os

bucket = os.environ["BUCKET_NAME"]
```

Once a version is published, its environment variables are locked. To change them, update the unpublished function configuration and publish another version.

### Example: Promoting Staging to Production

Suppose you want to promote version 2 into production after testing.

```mermaid
flowchart TD
    P[prod alias] --> V1[Version 1]
    S[staging alias] --> V2[Version 2]
    V1 --> B1["S3: app-prod-bucket"]
    V2 --> B2["S3: app-staging-bucket"]
```

Before promotion:

| Alias | Lambda version | BUCKET_NAME |
| --- | --- | --- |
| `prod` | 1 | `app-prod-bucket` |
| `staging` | 2 | `app-staging-bucket` |

After pointing the production alias to version 2:

```mermaid
flowchart TD
    P[prod alias] --> V2[Version 2]
    S[staging alias] --> V2
    V2 --> B2["S3: app-staging-bucket"]
```

> **Warning:** Production is now using the staging bucket because version 2 contains the staging environment configuration.

## Best Practices

A better approach is to deploy the same tested application code into separate Lambda functions, each with its own environment-specific configuration.

Versions can have different execution role ARNs. Follow the principle of least privilege:

- Staging should only be able to access staging resources.
- Production should only be able to access production resources.

## Key Takeaway

Lambda versions and aliases provide deployment isolation, not automatic environment isolation. Separate environment-specific resources, configuration, and IAM permissions to protect production infrastructure.
