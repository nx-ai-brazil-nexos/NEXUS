# Design Brief — NEXUS OS Desktop (futurista / estilista / "only perfect")

## Objective
Personalizar a interface da máquina aberta NEXUS (NEXUS OS Community Preview) com uma direção visual
futurista, estilista e de altíssimo nível estético, mantendo a identidade e o propósito defensivo
da plataforma (centro de segurança, módulo, assistente, dashboard local).

## Target audience
Operadores/avançados que consomem o avatar local (Nexus) e o Security Center; usuário final que abre
o desktop em um hardware desconhecido e espera um visual imersivo, "máquina do futuro", porém claro,
funcional e acessível.

## Aesthetic direction
- **Futurismo calmo, não caótico.** Foco em profundidade, blur, glow, grade sutil, luz "aurora".
- Evitar gradientes genéricos de índigo/roxo. Usar paleta escura quase-negra com mint/teal (identidade
  atual NEXUS) + ciano de acento, com acentos em violeta profundo somente pontuais.
- Glassmorphism refinado: superfícies translúcidas com borda 1px em branco 8% e sombra azulada.
- Tipografia: display sans futurista (interpolado/fluid) para títulos + mono espaçado para dados/eyebrow.
- Motion: micro-transições suaves, parallax sutil no hero, glow seguindo o cursor sem lagar.

## Content structure (manter seções existentes do desktop)
1. Barra superior/brand: nome do sistema, estado de serviços, relógio.
2. Hero/greeting: saudação do Nexus, data/hora, busca.
3. Grid de cards de módulos (Security Center, Godseye, Saturn, OpenJarvis, Tor, DNSCrypt...).
4. Painel lateral / status: health, eventos, módulos instalados vs orientação.
5. Footer/notice.

## Typography direction
- Display: system stack futurista (Inter, "Segoe UI" fallback) com weight 700/800 e tracking negativo.
- Mono: "JetBrains Mono"/"Cascadia Code"/ui-monospace para labels técnicos, status, endpoints.

## Color direction
- Base: #05090B / #0A1216 surfaces.
- Mint primário: #7DF5C8 / #5EEAD4.
- Ciano: #67E8F9.
- Violeta de borda: #8B7CF6 (sutil).
- Texto: #E8F4F1 principal, #8FA8A3 secundário.

## What makes it memorable
- Uma leve "aura" radial que segue o cursor (pointer-tracking) com opacidade baixa.
- Brilho (glow) nos cards ativos via `box-shadow` com blur.
- Tipografia mono para status, mantendo a calma.

## Image needs
- Nenhuma imagem externa; ilustração/vidro, gradientes, blur e SVG para ícones. O prompt interno do avatar
  (nexus) já existe; não duplicar assets externos.

## User constraints
- Deve continuar 100% funcional: eventos WebSocket, busca de cards, toast, settings view, clock.
- Deve manter acessibilidade básica (contraste) e responsividade mobile.
- Não pode quebrar JS existente: `clock()`, busca com `data-app`/`data-category`, toast, views.
- Tamanho: manter HTML/CSS/JS vanilla único (o arquivo atual é estilos inline + script no mesmo arquivo).

## Output path
Implementação produzida em: `C:\Users\Salles\AppData\Local\Temp\opencode\nexus-futuristic-design\index.html`

## Evaluation criteria
1. Clareza: não sacrificar legibilidade do conteúdo por decoração.
2. Executado sem erros console (JS).
3. Consistência de tokens (cores, raio, sombras).
4. Responsividade mobile.
5. Estado visual "perfeito": espaçamento, escala, hierarchy.
