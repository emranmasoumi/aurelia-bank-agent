# Aurelia Credit Knowledge Base

## Purpose

This directory stores the source documents and processed artifacts
used by the Aurelia Bank Agent credit knowledge system.

## Directory Structure

- sources/demo: Synthetic documents for development and testing.
- sources/public: Official public regulations and guidance.
- sources/internal: Verified internal credit policies.
- processed/docling: Parsed document outputs.
- processed/chunks: Text chunks prepared for retrieval.
- manifests: Document metadata and processing records.

## Source Classification

Every document must be classified as one of:

- demo
- public
- internal

Synthetic demo policies must never be presented as real bank policies.

## Document Requirements

Each registered document should have:

- document_id
- title
- source_type
- source_url
- version
- effective_date
- jurisdiction
- document_status
- processed_at

## Security

- Never commit API keys, passwords, or customer banking data.
- Internal documents must not be published in the public repository.
- Do not send confidential documents to public AI APIs.

## Traceability

Every retrieved chunk must retain a reference to its original document,
including its document ID, version, page number, and section when available.

## Important

The absence of verified lending policy documents must be reported explicitly.
The system must never invent credit policies or treat synthetic examples
as authoritative lending rules.
