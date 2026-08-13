# HIPAA Security Rule Technical Safeguard Mapping (Aligned, Not a Certification)

This maps the engagement's findings and fixes to the technical safeguard categories in the HIPAA Security Rule (45 CFR §164.312). This is an alignment reference, not a compliance certification or a claim of a formal HIPAA audit.

| Safeguard | Requirement (summarized) | How this engagement addressed it |
|---|---|---|
| Access control (§164.312(a)) | Unique user identification, automatic logoff, encryption/decryption of ePHI at rest where appropriate | Cross-tenant access-control gaps closed (FIND-01, FIND-02); see [`../findings/`](../findings/) |
| Audit controls (§164.312(b)) | Hardware, software, and procedural mechanisms to record and examine activity in systems containing ePHI | Audit logging gaps addressed; see [`audit-logging.md`](audit-logging.md) |
| Integrity (§164.312(c)) | Protect ePHI from improper alteration or destruction | The cross-tenant edit path (FIND-01) directly threatened integrity; fixed via the same access-control remediation |
| Transmission security (§164.312(e)) | Guard against unauthorized access to ePHI transmitted over a network | Out of scope for this engagement's findings; TLS configuration was reviewed separately and not flagged |

## File-upload considerations

The document-upload path (feeding into the storage flow in [`../tenant-model/phi-data-flow.md`](../tenant-model/phi-data-flow.md)) was reviewed for file-type restriction and validation as part of the broader access-control review; the cross-tenant retrieval gap on uploaded documents is FIND-02.
