# Analysis-only references

User-provided references: [Capri Desktop](https://github.com/lachydotmcg/capri-desktop) and [CaprICE](https://github.com/RajareCorp/CaprICE).

**Explicit user rule:** analyze their code, but do not take it. Seneca uses no copied/translated source, artwork, voices, hooks, installers or dependencies from either project. The rule applies regardless of whether reuse permission might later be available. Seneca's own approved avatar assets and normal third-party framework dependencies remain separate.

Static analysis identified useful product questions: how a companion tracks a support surface, how it recovers safely, where provider policy belongs, what context leaves the device, and how cancellation and privacy controls are communicated. Neither external app was installed or run.

Seneca's prototype addresses its own requirements through a Python/Qt native shell, its own 3D avatar/controller, native Qt Network requests, transactional conversation history, explicit cloud-context review and a focus clock. It does not patch another app, execute code mods, mirror the external projects' UI or use their control architecture.

The prior review found Capri's PolyForm Noncommercial license and no explicit reuse license file in the inspected CaprICE tree. Those findings are recorded for provenance, not as a request to copy code. The native-alpha folder retains the longer historical analysis. Future Seneca work should start from the user's brief, Seneca's own interfaces and authoritative platform documentation.
