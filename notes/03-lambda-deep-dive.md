# 03 — AWS Lambda Deep Dive

> Study notes transcribed and organized from **AWS Lambda.pdf** (20 pages). Topics follow the original handwritten notes. Some unclear or cut-off text has been marked rather than inferred.

## 1. AWS Lambda Overview

**AWS Lambda** is a compute service that runs code without requiring you to provision or manage a server (**serverless**).

### Lambda event functions

- Run code in response to events or API calls.
- Connect a function to a trigger such as **API Gateway**, **Amazon S3**, **Amazon SQS**, or **Amazon EventBridge**.
- Each invocation runs independently with **no shared state**; Lambda can scale horizontally to meet demand.

### Lambda web functions

- Run web applications and API backends as HTTP servers.
- For example, Node.js code can listen on a port and handle HTTP requests.

### Lambda microVMs

- Lambda uses isolated compute environments (microVMs).
- The notes describe near-instant startup and an environment lifetime of approximately **8 hours**.

### Execution role

An **execution role** is an AWS Identity and Access Management (**IAM**) role that gives a Lambda function permission to access AWS services and resources.

## 2. Event Function Code

A Lambda function written in Python can contain more than one Python function, but the **Lambda handler** is the entry point.

```python
def lambda_handler(event, context):
    # Process the incoming event
    return {"statusCode": 200, "body": "Success"}
```

The handler accepts two arguments:

- **`event`**: a JSON-formatted document containing data for the function to process.
- **`context`**: information about the invocation and execution environment.

**Logging:** use Python `print()` statements or the `logging` library.

## 3. Related AWS Services

| Service category | AWS services from the notes |
| --- | --- |
| Compute | AWS Lambda; Lambda@Edge |
| Orchestration | AWS Step Functions |
| Storage | Amazon S3 |
| Data stores | Amazon DynamoDB |
| Event bus | Amazon EventBridge |
| Interprocess messaging | Amazon SNS; Amazon SQS |
| API integration | Amazon API Gateway; AWS AppSync |
| Developer tools | AWS Cloud Development Kit (CDK); AWS Serverless Application Model (SAM) |

## 4. Benefits of Using Lambda

- Run code without provisioning or maintaining servers.
- Invoke functions automatically in response to an event.
- Scale automatically.
- Use built-in monitoring and logging with **Amazon CloudWatch**.

A **Lambda function** is a self-contained application component, ready to run and **stateless**. Its behavior depends on how triggers and connections (**event sources**) are configured.

## 5. Invocation Models

### Synchronous invocation

The client invokes a Lambda function and **waits for its response**.

- Invocation and response occur in the same request flow.
- The notes say Lambda does not provide built-in retries for this model; the caller must manage retries.

```text
Client ─── request/event ───> Lambda function
Client <───── response ───── Lambda function
```

### Asynchronous invocation

The client invokes the Lambda function without waiting for completion.

- Events are queued for processing.
- **Destinations** can be configured for successful and failed invocations without writing extra routing code.

```text
Client ─── event ───> Event queue ───> Lambda function
```

### Polling invocation

- Lambda integrates with queue-based and streaming services.
- AWS manages polling and invokes the function with the retrieved records.
- Retry behavior varies with the event source.

### Execution environment

A Lambda execution environment is **secure and isolated**.

## 6. Cold Starts and Warm Starts

A Lambda invocation passes through stages represented in the notes as:

```text
Extension init → Runtime init → Function init → Invoke → Runtime shutdown / Extension shutdown
```

**Cold start:** an invocation is routed to a new execution environment. Lambda must initialize the environment, download the code, initialize the runtime, and initialize any required packages and dependencies.

**Warm start:** an invocation is routed to an existing, available execution environment. It can skip much of the initialization work, leaving mainly the compute required for the invocation.

**Provisioned concurrency** prepares concurrent execution environments before invocations arrive.

### Cold-start optimization practices

1. Store and reference dependencies locally.
2. Limit repeated initialization of variables.
3. Check for and reuse existing connections.
4. Use temporary (`/tmp`) space for transient data.
5. Ensure background processes complete appropriately.

## 7. Lambda Permissions

There are two sides to permissions:

1. Permission for a principal or service to **invoke the function**.
2. Permission for the **function to access other resources**.

Lambda is integrated with **IAM**.

### Execution role and trust policy

An **execution role** gives a Lambda function permission to interact with other services. You supply the role when creating the function.

- Follow the **principle of least privilege**.
- Use IAM Access Analyzer to help identify required permissions.
- A **trust policy** defines which principal can assume the role, for example the AWS Lambda service principal.
- The execution role's permissions then determine which AWS actions the function can perform.

### Resource-based policy / function policy

A **resource-based policy** tells Lambda which principals are allowed to invoke the function.

- Created or updated when you attach certain triggers to the function.
- Can allow the event source to call **`lambda:InvokeFunction`**.

### AWS SAM

The **AWS Serverless Application Model (AWS SAM)** can help manage permissions and other serverless resources.

## 8. Mock Testing Lambda Functions in Python

The notes describe the following Python mocking tools:

| Tool | Purpose |
| --- | --- |
| `MagicMock()` | Creates a fake object that can simulate methods and track calls. |
| `monkeypatch.setattr()` | Temporarily replaces an attribute with a fake implementation during a pytest test; restores it afterward. |
| `return_value` | Controls the value a mocked method returns, such as a fake S3 response containing `"Hello from S3!"`. |
| `side_effect` | Simulates an exception or another effect. |
| `assert_called_once_with()` | Checks that a mock was called once with the expected arguments, such as an S3 bucket and key. |

These techniques let you test the handler without calling real AWS services.

## 9. Deployment Packages

The notes identify **two deployment package types**:

1. **`.zip` file archives** — create and upload a ZIP package (the notes mention uploading via S3).
2. **Container images** — build a container image and push it to **Amazon Elastic Container Registry (ECR)**.

## 10. AWS Serverless Application Model (SAM)

**AWS SAM** is an open-source framework for building serverless applications.

- Define your application in **YAML**.
- SAM transforms and expands SAM-specific syntax into **AWS CloudFormation** syntax.
- SAM is an extension of AWS CloudFormation.
- It streamlines creating a stack and deploying equivalent stacks to other accounts.

### CI/CD tools mentioned

- **AWS CodeBuild:** automates packaging/building and testing code before deployment.
- **AWS CodeDeploy:** mentioned as a deployment tool.

## 11. Configuring Lambda Performance

Three main settings determine how a Lambda function performs:

### Memory

- Lambda allocates CPU and other resources in proportion to configured memory.
- The notes state memory can be configured up to **10 GB**.
- Use **AWS Lambda Power Tuning** to help find an appropriate memory configuration.
- Cost considerations include execution time and allocated memory, expressed as **GB-seconds**.

### Timeout

- **Timeout** is the maximum time a function can run.
- The notes state a maximum timeout of **900 seconds (15 minutes)**.
- **Load testing** helps identify an appropriate timeout value.

### Concurrency

**Concurrency** describes how many function instances can run simultaneously. If one request is still being processed when another arrives, another execution environment may be allocated.

- **Unreserved concurrency:** account concurrency capacity not allocated to specific functions.
- **Reserved concurrency:** sets aside concurrency capacity and guarantees an upper bound for a function.
- **Provisioned concurrency:** initializes a requested number of function environments in advance so they can respond quickly; unlike reserved concurrency, it has an additional cost.
- The notes mention a **default regional concurrency quota of 1,000**, which can vary by account or quota changes.

#### Reasons to limit concurrency

1. Limit costs.
2. Regulate how quickly a batch of events is processed.
3. Match capacity of downstream resources that cannot scale as quickly as Lambda.

## 12. Deploying and Testing Serverless Applications

AWS SAM can create a CloudFormation stack and deploy a similar stack to multiple accounts.

### Versions

**Versioning** helps manage function deployments. Publishing creates an **immutable snapshot** of a Lambda function version.

Example workflow from the notes:

1. Keep production on **version 1**.
2. Update **`$LATEST`** with a new feature.
3. Publish **version 2** and test it.
4. After testing succeeds, direct production traffic to version 2.

### Aliases

An **alias** is a pointer to a specific published function version.

- Example aliases: `dev`, `prod`, and `test`.
- You can invoke a version using its alias ARN.

```text
$LATEST  ← development
Version 1 ← production (initial)
Version 2 ← new version under test / later production
Version 3 ← another published version
```

## 13. Monitoring and Troubleshooting

Lambda reports metrics through **Amazon CloudWatch**.

### Metrics mentioned

| Metric | Meaning in the notes |
| --- | --- |
| Invocations | Number of times a function runs. |
| Duration | Time the function spends processing. |
| Errors | Invocations resulting in an error. |
| Throttles | Invocations rejected due to a concurrency limit. |
| IteratorAge | Time lag related to processing records from a stream. |
| DeadLetterErrors | Problems sending records to a dead-letter queue. |
| ConcurrentExecutions | Number of function instances processing events concurrently. |

### CloudWatch Lambda Insights

A monitoring and troubleshooting solution for serverless applications on Lambda.

- Emits performance log events for invocations.
- Uses **CloudWatch Embedded Metric Format (EMF)**.
- Includes an **Insights dashboard** that aggregates runtime metrics for functions in an AWS account.
- Helps identify overutilized and underutilized functions.

### AWS X-Ray for Lambda

Visualizes application components and traces requests.

- View **timing performance**.
- Identify the call flow between Lambda functions and API calls.
- Trace the timing and path of an invocation to find bottlenecks and failures.
- The notes describe **dwell time** in the trace as time an invocation spends in a queue.

### AWS CloudTrail

- Helps audit an application by recording API actions made against AWS resources.
- Can be used to audit serverless deployments and investigate or roll back unplanned deployments.

## 14. Dead-Letter Queues (DLQs)

A **dead-letter queue** helps capture application errors that require investigation.

- Move failed events or error records to the dead-letter queue where supported.
- Review the queue and manually investigate or fix the issue.

---

## Quick Review Checklist

- [ ] Explain event functions vs. web functions.
- [ ] Identify `event`, `context`, and the Lambda handler.
- [ ] Compare synchronous, asynchronous, and polling invocation models.
- [ ] Explain cold starts, warm starts, and provisioned concurrency.
- [ ] Differentiate trust policies, execution-role permissions, and resource-based function policies.
- [ ] Mock AWS SDK calls with `MagicMock`, `monkeypatch`, `return_value`, and `side_effect`.
- [ ] Compare ZIP and container-image deployments.
- [ ] Describe AWS SAM and CloudFormation.
- [ ] Explain memory, timeout, and the three concurrency concepts.
- [ ] Describe versions, `$LATEST`, and aliases.
- [ ] Choose between CloudWatch metrics, Lambda Insights, X-Ray, CloudTrail, and dead-letter queues.

*Source: handwritten notes in `AWS Lambda.pdf`, pages 2–20. This file organizes and lightly clarifies the handwritten material; it is not a separate check of current AWS service limits.*
