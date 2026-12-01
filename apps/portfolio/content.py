"""Conteúdo do portfólio, carregado no banco por `python manage.py sync_portfolio`.

Fontes: currículo 2026 e descrições/READMEs dos repositórios no GitHub.
Nenhum número aqui pode ser inventado: se não está no currículo ou no README, não entra.
"""
from datetime import date

GH = "https://github.com/guialmm/"
M = "media/projects/"

PROJECTS = [
    # ── Destaques (is_featured), na ordem dos painéis da home ──
    {
        "slug": "navalha", "short_code": "NV", "title": "Navalha", "year": 2026, "org": "guialm",
        "category": "ai", "status": "completed", "is_featured": True, "order": 0, "badge": "",
        "description": "Recepcionista de voz com IA para barbearia: atende em tempo real e marca, remarca e "
                       "cancela horários com chamadas de ferramenta.",
        "long_description": (
            "Agente que atende por voz em tempo real e marca, remarca e cancela horários com chamadas de ferramenta.\n\n"
            "Uma restrição de exclusão no PostgreSQL impede horário duplo mesmo com pedidos simultâneos: "
            "a regra mora no banco, não na IA.\n\n"
            "Cada conversa registra transcrição, custo e latência, e o agente passa por avaliações automáticas "
            "com um cliente simulado."
        ),
        "stack_tags": "Python, LiveKit Agents, Gemini Live, FastAPI, PostgreSQL, Next.js, Docker, Render, Vercel",
        "github_url": GH + "navalha", "live_url": "https://navalha1.vercel.app", "paper_url": "",
        "metrics": [
            {"label": "latência por resposta", "value": "~1,3 s"},
            {"label": "horário duplo", "value": "impedido no banco"},
            {"label": "avaliação", "value": "cliente simulado"},
        ],
        "architecture": [
            {"label": "cliente", "detail": "a pessoa fala pelo navegador"},
            {"label": "LiveKit·Gemini", "detail": "LiveKit Agents + Gemini Live: voz para voz em tempo real"},
            {"label": "FastAPI", "detail": "tool calls: agendar · remarcar · cancelar"},
            {"label": "Postgres", "detail": "restrição de exclusão: sem horário duplo"},
        ],
        "media": [
            {"kind": "video", "path": M + "navalha/demo.mp4", "poster": M + "navalha/demo.webp",
             "caption": "Demonstração: marcando um horário por voz"},
            {"kind": "image", "path": M + "navalha/print-1.webp", "poster": "", "caption": "Tela da recepção"},
        ],
    },
    {
        "slug": "loja-lince", "short_code": "LN", "title": "Loja Lince", "year": 2026, "org": "guialm",
        "category": "web", "status": "completed", "is_featured": True, "order": 1, "badge": "cliente",
        "description": "Loja virtual para uma marca de roupas, cliente pagante: catálogo, carrinho e checkout.",
        "long_description": (
            "Projeto para cliente pagante da Guialm Software: loja virtual de uma marca de roupas, com catálogo, "
            "carrinho e checkout.\n\n"
            "O site foi construído primeiro como protótipo navegável em HTML, CSS e JavaScript, para aprovar o "
            "visual com a cliente antes de montar o tema na plataforma final. Inclui páginas de categoria, produto, "
            "busca e as páginas institucionais (trocas, envio, medidas, FAQ)."
        ),
        "stack_tags": "HTML, CSS, JavaScript, Vercel",
        "github_url": "", "live_url": "https://lince-loja.vercel.app", "paper_url": "",
        "metrics": [],
        "architecture": [],
        "media": [
            {"kind": "image", "path": M + "lince/print-1.webp", "poster": "", "caption": "Página inicial"},
            {"kind": "image", "path": M + "lince/print-2.webp", "poster": "", "caption": "Catálogo com filtro por categoria"},
            {"kind": "image", "path": M + "lince/print-3.webp", "poster": "", "caption": "Página de produto"},
        ],
    },
    {
        "slug": "sexto-homem", "short_code": "SH", "title": "Sexto Homem", "year": 2026, "org": "guialm",
        "category": "ai", "status": "completed", "is_featured": True, "order": 2, "badge": "",
        "description": "Newsletter diária da NBA em português, escrita por IA e enviada toda manhã, sem servidor.",
        "long_description": (
            "Workflow em n8n que coleta placares, notícias e o relatório oficial de lesões da NBA (um PDF sem "
            "estrutura), escreve a edição com IA e envia uma versão personalizada para cada leitor.\n\n"
            "Sem servidor: o n8n sobe dentro do GitHub Actions toda manhã, disparado pelo Vercel Cron.\n\n"
            "A IA nunca decide fatos: placares e links vêm das fontes. E ninguém recebe a mesma edição duas vezes."
        ),
        "stack_tags": "n8n, JavaScript, Gemini, PostgreSQL (Neon), Next.js, GitHub Actions, Vercel, Brevo",
        "github_url": GH + "sexto-homem", "live_url": "https://sextohomem.vercel.app", "paper_url": "",
        "metrics": [
            {"label": "servidor", "value": "nenhum"},
            {"label": "edição repetida", "value": "nunca"},
            {"label": "fatos", "value": "das fontes, não da IA"},
        ],
        "architecture": [
            {"label": "Vercel Cron", "detail": "dispara o workflow toda manhã"},
            {"label": "n8n·Actions", "detail": "o n8n sobe dentro do GitHub Actions"},
            {"label": "Gemini", "detail": "escreve a edição; placares e links vêm das fontes"},
            {"label": "Brevo", "detail": "envia; o Neon guarda quem já recebeu"},
        ],
        "media": [
            {"kind": "image", "path": M + "sexto-homem/print-1.webp", "poster": "",
             "caption": "Página de inscrição com a edição do dia"},
        ],
    },
    {
        "slug": "vitrine", "short_code": "VT", "title": "Vitrine", "year": 2026, "org": "guialm",
        "category": "backend", "status": "completed", "is_featured": True, "order": 3, "badge": "",
        "description": "E-commerce completo com Stripe, estoque reservado no checkout e testes de ponta a ponta a cada push.",
        "long_description": (
            "Pagamento via Stripe com webhooks idempotentes, reserva de estoque com expiração, refresh token "
            "rotativo com detecção de reuso, reembolsos protegidos contra duplicidade e e-mails transacionais em fila.\n\n"
            "Testes de ponta a ponta em Docker rodam a cada push."
        ),
        "stack_tags": "FastAPI, PostgreSQL, Redis, React, TypeScript, Stripe, Docker, GitHub Actions, Render, Vercel",
        "github_url": GH + "vitrine", "live_url": "https://vitrine-phi-nine.vercel.app", "paper_url": "",
        "metrics": [
            {"label": "webhooks", "value": "idempotentes"},
            {"label": "testes", "value": "E2E a cada push"},
            {"label": "refresh token", "value": "rotativo"},
        ],
        "architecture": [
            {"label": "React", "detail": "loja e checkout"},
            {"label": "FastAPI", "detail": "reserva estoque com expiração no checkout"},
            {"label": "Stripe", "detail": "webhooks idempotentes: um evento, um efeito"},
            {"label": "Postgres·Redis", "detail": "pedidos no Postgres; fila de e-mails no Redis"},
        ],
        "media": [
            {"kind": "video", "path": M + "vitrine/demo.mp4", "poster": M + "vitrine/demo.webp",
             "caption": "Demonstração: da vitrine ao pagamento"},
        ],
    },
    {
        "slug": "eyeguideai", "short_code": "EG", "title": "EyeGuideAI", "year": 2025, "org": "inatel",
        "category": "ai", "status": "completed", "is_featured": True, "order": 4, "badge": "",
        "description": "Controle do mouse pelo olhar com webcam comum, para pessoas com ELA e paralisia motora. "
                       "Iniciação científica no INATEL, com artigo publicado.",
        "long_description": (
            "Sistema de acessibilidade por rastreamento ocular para pessoas com ELA e paralisia motora, "
            "desenvolvido na iniciação científica do INATEL (CS&I Lab / WAI Lab).\n\n"
            "Rede neural própria treinada com 2.300 imagens, sem hardware especializado: só uma webcam comum.\n\n"
            "Apresentado na 43ª FETIN e no HackTown; resultados publicados em artigo científico (INCITEL 2026)."
        ),
        "stack_tags": "Python, OpenCV, TensorFlow, PyTorch, Dlib, NumPy",
        "github_url": GH + "ic-eyetracking", "live_url": "",
        "paper_url": "https://raw.githubusercontent.com/guialmm/ic-eyetracking/main/Gaze_Tracking.pdf",
        "metrics": [
            {"label": "imagens de treino", "value": "2.300"},
            {"label": "hardware", "value": "webcam comum"},
            {"label": "artigo", "value": "INCITEL 2026"},
        ],
        "architecture": [
            {"label": "webcam", "detail": "câmera comum, sem hardware especializado"},
            {"label": "OpenCV", "detail": "detecta o rosto e recorta a região dos olhos"},
            {"label": "rede própria", "detail": "treinada com 2.300 imagens; estima o ponto do olhar"},
            {"label": "cursor", "detail": "move o mouse para onde a pessoa olha"},
        ],
        "media": [],
    },
    {
        "slug": "sonar", "short_code": "SN", "title": "Sonar", "year": 2026, "org": "guialm",
        "category": "ai", "status": "completed", "is_featured": True, "order": 5, "badge": "",
        "description": "Agente de vagas: reúne vagas de várias fontes, mede o encaixe com o currículo explicando os "
                       "motivos com citações e sinaliza vagas fantasmas.",
        "long_description": (
            "Reúne vagas de várias fontes e mede o encaixe com o currículo, explicando os motivos com citações "
            "conferidas.\n\n"
            "Também sinaliza vagas fantasmas, aquelas anunciadas sem intenção real de contratar."
        ),
        "stack_tags": "Python, FastAPI, Gemini, PostgreSQL (Neon) + pgvector, Next.js, Render, Vercel",
        "github_url": GH + "sonar", "live_url": "https://sonar-vagas.vercel.app", "paper_url": "",
        "metrics": [],
        "architecture": [
            {"label": "Next.js", "detail": "você envia o currículo em PDF"},
            {"label": "FastAPI", "detail": "extrai o perfil e busca vagas"},
            {"label": "pgvector", "detail": "busca híbrida: sentido (HNSW) + palavra-chave, no Neon"},
            {"label": "Gemini", "detail": "embeddings e explicações com citações conferidas"},
        ],
        "media": [
            {"kind": "image", "path": M + "sonar/print-1.webp", "poster": "", "caption": "Início: envio do currículo"},
            {"kind": "image", "path": M + "sonar/print-2.webp", "poster": "", "caption": "Vagas ordenadas por encaixe"},
            {"kind": "image", "path": M + "sonar/print-3.webp", "poster": "", "caption": "Por que a vaga encaixa, com citações"},
        ],
    },
    {
        "slug": "carteira", "short_code": "CT", "title": "Carteira", "year": 2026, "org": "guialm",
        "category": "backend", "status": "completed", "is_featured": True, "order": 6, "badge": "",
        "description": "API de carteira digital com transferências estilo Pix: livro-razão de partidas dobradas e "
                       "transferências idempotentes, corretas sob concorrência.",
        "long_description": (
            "API de uma carteira digital com transferências estilo Pix: conta, depósito, transferência por conta ou "
            "por chave Pix, extrato e notificações.\n\n"
            "O saldo vem de um livro-razão de partidas dobradas, as transferências são idempotentes e continuam "
            "corretas com centenas de pedidos simultâneos na mesma conta. Os eventos saem para o RabbitMQ por um "
            "outbox transacional.\n\n"
            "Testes com JUnit 5 e Testcontainers (bancos e filas de verdade, sem mocks), teste de carga com k6, CI no "
            "GitHub Actions e deploy na AWS (EC2, RDS, ECR) com a infraestrutura em Terraform."
        ),
        "stack_tags": "Java 25, Spring Boot 4, PostgreSQL, RabbitMQ, Testcontainers, k6, Terraform, AWS",
        "github_url": GH + "carteira", "live_url": "https://3-128-146-167.sslip.io/docs", "paper_url": "",
        "metrics": [
            {"label": "saldo", "value": "partidas dobradas"},
            {"label": "transferências", "value": "idempotentes"},
            {"label": "testes", "value": "Testcontainers + k6"},
        ],
        "architecture": [
            {"label": "cliente", "detail": "transferência por conta ou chave Pix"},
            {"label": "Spring API", "detail": "idempotente: o retry não cobra duas vezes"},
            {"label": "razão", "detail": "partidas dobradas: o saldo é a soma dos lançamentos"},
            {"label": "Postgres", "detail": "correto com centenas de pedidos simultâneos na mesma conta"},
            {"label": "RabbitMQ", "detail": "eventos saem por outbox transacional"},
        ],
        "media": [],
    },
    # ── Arquivo ──
    {
        "slug": "olist-ecommerce-analytics", "short_code": "OL", "title": "Olist E-Commerce Analytics", "year": 2026,
        "org": "pessoal", "category": "web", "status": "completed", "is_featured": False, "order": 10, "badge": "",
        "description": "Dashboard de analytics sobre ~100 mil pedidos reais de e-commerce brasileiro (2016-2018), "
                       "com filtros cruzados, export CSV e um modelo de ML de risco de avaliação negativa.",
        "long_description": "",
        "stack_tags": "MySQL, FastAPI, Python, pandas, scikit-learn, React, TypeScript, Recharts, Leaflet, Docker",
        "github_url": GH + "olist-ecommerce-analytics", "live_url": "https://olist-ecommerce-analytics-nine.vercel.app",
        "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "hatebr-nlp", "short_code": "HB", "title": "HateBR NLP", "year": 2026, "org": "pessoal",
        "category": "ai", "status": "in_progress", "is_featured": False, "order": 11, "badge": "",
        "description": "Fine-tuning de BERTimbau para detectar discurso de ódio em português, com o corpus HateBR "
                       "(7.000 comentários do Instagram anotados por especialistas).",
        "long_description": "", "stack_tags": "Python, BERTimbau, Transformers, PyTorch",
        "github_url": GH + "hatebr-nlp", "live_url": "", "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "drowsyguard", "short_code": "DG", "title": "DrowsyGuard", "year": 2026, "org": "pessoal",
        "category": "ai", "status": "completed", "is_featured": False, "order": 12, "badge": "",
        "description": "Detecção de sonolência em tempo real para motoristas: métricas faciais com MediaPipe e um "
                       "modelo BiLSTM + MobileNetV2 treinado no dataset UTA-RLDD.",
        "long_description": "", "stack_tags": "Python, MediaPipe, OpenCV, TensorFlow, Keras",
        "github_url": GH + "DrowsyGuard", "live_url": "", "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "taskflow", "short_code": "TF", "title": "TaskFlow", "year": 2026, "org": "pessoal",
        "category": "web", "status": "completed", "is_featured": False, "order": 13, "badge": "",
        "description": "Gerenciador de projetos com quadro Kanban, autenticação JWT, FastAPI + PostgreSQL e React 18.",
        "long_description": "", "stack_tags": "FastAPI, PostgreSQL, React 18, TypeScript, JWT, Docker",
        "github_url": GH + "taskflow", "live_url": "", "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "repquest", "short_code": "RQ", "title": "RepQuest", "year": 2026, "org": "inatel",
        "category": "web", "status": "completed", "is_featured": False, "order": 14, "badge": "em equipe",
        "description": "Gerenciador de repúblicas estudantis (despesas, membros, tarefas) feito em grupo na disciplina "
                       "de Engenharia de Software do INATEL, com testes e CI em React Native.",
        "long_description": "", "stack_tags": "React Native, Expo, TypeScript",
        "github_url": "https://github.com/C14-INATEL/RepQuest", "live_url": "", "paper_url": "",
        "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "repsquad", "short_code": "RS", "title": "RepSquad", "year": 2026, "org": "pessoal",
        "category": "web", "status": "completed", "is_featured": False, "order": 15, "badge": "em equipe",
        "description": "App de treinos de musculação feito em trio para praticar trabalho em time.",
        "long_description": "", "stack_tags": "Expo, React Native, FastAPI, Python",
        "github_url": GH + "repsquad", "live_url": "", "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "pomoflow", "short_code": "PF", "title": "Pomoflow", "year": 2026, "org": "pessoal",
        "category": "cli", "status": "completed", "is_featured": False, "order": 16, "badge": "",
        "description": "Timer Pomodoro como CLI Python (publicado no PyPI) e PWA com React, com histórico, "
                       "estatísticas e modo offline.",
        "long_description": "", "stack_tags": "Python, Typer, React, TypeScript, Vite, PWA",
        "github_url": GH + "pomoflow", "live_url": "https://pomoflow-blush.vercel.app", "paper_url": "",
        "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "virtualcalculator", "short_code": "VC", "title": "VirtualCalculator", "year": 2025, "org": "pessoal",
        "category": "ai", "status": "completed", "is_featured": False, "order": 17, "badge": "",
        "description": "Calculadora operada por gestos: detecta a mão com MediaPipe e usa o gesto de pinça para "
                       "apertar os botões, sem toque.",
        "long_description": "", "stack_tags": "Python, MediaPipe, OpenCV, NumPy",
        "github_url": GH + "VirtualCalculator", "live_url": "", "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "facial-landmark", "short_code": "FL", "title": "Facial Landmark", "year": 2024, "org": "pessoal",
        "category": "ai", "status": "completed", "is_featured": False, "order": 18, "badge": "",
        "description": "Detecção e visualização dos 68 pontos do rosto em tempo real com Dlib.",
        "long_description": "", "stack_tags": "Python, Dlib, OpenCV, NumPy",
        "github_url": GH + "FacialLandmark", "live_url": "", "paper_url": "", "metrics": [], "architecture": [], "media": [],
    },
    {
        "slug": "portfolio-django", "short_code": "PD", "title": "Portfolio Django", "year": 2026, "org": "pessoal",
        "category": "web", "status": "completed", "is_featured": False, "order": 19, "badge": "",
        "description": "Este site: Django 5 com admin para editar projetos, mídias e experiência, shader GLSL "
                       "escrito à mão e diagramas gerados a partir dos dados.",
        "long_description": "", "stack_tags": "Python, Django 5, PostgreSQL, WebGL, CSS",
        "github_url": GH + "portfolio-django", "live_url": "https://portfolio-django-opal.vercel.app", "paper_url": "",
        "metrics": [], "architecture": [], "media": [],
    },
]

EXPERIENCES = [
    {
        "org": "Guialm Software", "role": "Fundador · desenvolvedor full stack",
        "start": date(2026, 1, 1), "end": None, "order": 0,
        "summary": "Loja virtual para uma marca de roupas, cliente pagante. Todos os produtos próprios saem daqui: "
                   "o agente de voz Navalha, a newsletter Sexto Homem, o e-commerce Vitrine, o agente de vagas Sonar "
                   "e a API Carteira, todos com testes automatizados, CI e deploy.",
        "project_slugs": ["loja-lince", "navalha", "sexto-homem", "vitrine", "sonar", "carteira"],
    },
    {
        "org": "Huawei", "role": "Estagiário",
        "start": date(2025, 8, 1), "end": date(2026, 1, 31), "order": 1,
        "summary": "Equipe multidisciplinar em projetos de TI e telecomunicações, em ambiente corporativo internacional.",
        "project_slugs": [],
    },
    {
        "org": "INATEL", "role": "Bolsista de Iniciação Científica · CS&I Lab / WAI Lab",
        "start": date(2024, 8, 1), "end": date(2025, 8, 31), "order": 2,
        "summary": "Desenvolvimento do EyeGuideAI, acessibilidade por rastreamento ocular para pessoas com ELA. "
                   "Apresentado na 43ª FETIN e no HackTown; artigo publicado no INCITEL 2026.",
        "project_slugs": ["eyeguideai"],
    },
]

SKILLS = [
    {"name": n, "category": c, "order": i}
    for c, names in [
        ("lang", ["Python", "TypeScript", "Java", "C++", "SQL"]),
        ("framework", ["FastAPI", "Django", "Spring Boot", "React", "Next.js", "React Native / Expo", "Tailwind CSS"]),
        ("ai", ["LLMs (Gemini)", "Agentes e chamadas de ferramenta", "Voz em tempo real (LiveKit)",
                "Avaliação automática de respostas", "OpenCV", "TensorFlow", "PyTorch", "MediaPipe"]),
        ("db", ["PostgreSQL", "Redis", "MySQL"]),
        ("tool", ["Docker", "GitHub Actions", "pytest", "n8n", "Terraform", "Render", "Vercel"]),
    ]
    for i, n in enumerate(names)
]
