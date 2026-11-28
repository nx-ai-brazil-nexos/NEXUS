# NEXUS OS 2026.11 — Fechamento da Fase

## Artefato principal
- ISO: `NexusDesktopOS-Security-2026.11-amd64.hybrid.iso`
- Tamanho: 634.388.480 B
- SHA-256: `dbc372560cb7e11e6a59d2f7ff9a5da730721179f9f32957d866597f4a8e6721`
- Build: `BUILD12_RC=0` (design + animação de boot incluídos)
- Local: `C:\Users\Salles\AppData\Local\Temp\opencode\NexusDesktopOS-Security-2026.11-amd64.hybrid.iso`

## VM `NEXUS` (f0cde943-3c51-4526-8b3a-5b62a9480d27)
- ISO anexada (SATA:0/dvddrive); root disk `NEXUS-root.vdi` (20 GB) em SATA:1.
- Ciclo boot → shutdown concluído; estado final `VMState="poweroff"`.
- Tela preta pós-kernel ~75 s (em aberto); ACPI shutdown não respondeu (poweroff forçado).

## Box `NEXUS-NEW` (071b8c8f-f4b4-4c8f-86ad-957af71dc7ef)
- Criada nativa VirtualBox — pronta para simulação do zero (sem Ubuntu/WSL/Debian).

## Adoção de linguagem(s)
- **NHL (NEXUS Harmony Language)** — linguagem máquina↔máquina nova: `nexus-os/language/` (`README.md`, `nexuslang.py`, `H`, tokens A–F, banda 0–12, encode/decode, sem hierarquia).
- Stack adotada: Python 3 (core/services/tests), JavaScript/Node (Godseye/UI), C#/.NET 10 (Windows/setup), Bash/PowerShell (build/automation), UI pt-BR.

## Criptografia de login
- `nexus-os/core/login_crypto.py`: ChaCha20-Poly1305 + AEAD, troca acelerada, AAD `NEXUS-LOGIN-V1`.

## Design / animação
- `nexus-os/index.html`: design futurista + animação de boot (`#bootIntro` ~5,2 s, reduced-motion).

## Testes
- `python3 -m unittest discover -s nexu-builder/tests -v`: 174 testes, 1 falha / 7 skips — todos ambientais (PowerShell ausente no Linux; KVM/backup/WSL).
- Nenhuma falha causada pelas mudanças desta fase.

## Git
- Staging only, sem commit.
- Staged: design+animação, mirror fix, `login_crypto.py`, NHL, `test_nexuslang.py`.

## Pendências conhecidas
- Tela preta pós-kernel no boot da VM (investigação em aberto).
- Harness PowerShell requer Windows PowerShell 5.1 (não roda no Linux).
- Wire final da criptografia login no serviço/fluxo real.
- Simulação do NEXUS do zero na box `NEXUS-NEW` (fase 2).

## Próxima sequência (fase 2)
1. Boot final com ISO + animação (validação visual; resolver tela preta).
2. Wire da criptografia login.
3. Simulação do NEXUS do zero na box `NEXUS-NEW`.
4. Implementação/adoção da NHL no projeto.
5. Iteração sobre erros no gargalo de boot; finalizar organização; stage final; sem commit.
