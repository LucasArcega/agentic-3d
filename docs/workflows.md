# Fluxos compartilhados por Claude e Codex

Use Python 3.10+ com PyYAML, NumPy, SciPy e Pillow. Trabalhe na raiz. As skills ficam em `.claude/skills`. Cada guia externo fica ao lado do adaptador em UPSTREAM.md com LICENSE e ORIGEM.md. Edite a fonte canônica e execute `python tools/check_skills.py --sync`, depois `python tools/check_skills.py` e `python -m unittest discover -s tests`. Reinicie a descoberta no cliente se a lista anterior ainda estiver em cache. O auditor confere sintaxe, caminhos, operadores, perfis e adaptadores. Use --runtime para exigir também executáveis e assets externos. Ele não executa renders.

## Planejamento e build

Use a tabela production de `projetos/divine_triad/modelos/horus_statue.plano.json` como exemplo. Cada chave corresponde a um model ou dependência adicional. Campos source e output são relativos ao projeto. As referências são vistas observadas. Gere sub-planos com `python tools/plan_check.py <plano.json> --model-plans`. Planos antigos ainda aceitam a rota Sculta implícita. Confira arquivos reais antes de modelar.

O build.json de cada projeto declara default, targets, godot e bake opcional. Cada alvo tem inputs, outputs e commands (listas de argumentos, relativas à raiz), com depends_on adicional para ordem, stdout para geradores que imprimem a fonte e config para cenas alternativas. Produzir uma entrada de outro alvo cria uma dependência automática. Revise comandos de manifestos confiáveis antes de executar. Não rode builds concorrentes. Os identificadores python, blender45 e blender53 resolvem o interpretador e as variáveis BLENDER_45 e BLENDER_53. GODOT seleciona o executável do motor. MPFB precisa da extensão no perfil 4.5. Só use --allow-brush-window com traços ativos e autorização para janela 5.3.

```
python tools/build.py divine_triad --dry-run
python tools/build.py divine_triad --target osiris_head
python tools/build.py divine_triad --target isis_colossus --validate --clay --shots=reference,isis
python tools/build.py divine_triad --changed --validate
python tools/build.py draculas_castle --full --validate
python tools/build.py print_parts --target shaft_bracket
```

O primeiro build gera os alvos selecionados. Os seguintes comparam SHA-256 das entradas, saídas e a receita. --full força regeneração. --target inclui pré-requisitos, sem consumidores. Para propagar uma alteração use --changed. No templo, figure_reliefs.py define reliefs e max_tris nas especificações intermediárias do Hórus e da Ísis. Com --validate, importe duas vezes e valide as configurações afetadas. --clay adia bake. O cache e o registro de comandos ficam em build/assets/<p>. Em falha os arquivos anteriores do alvo são recuperados. Alvos anteriores concluídos permanecem disponíveis. A exportação web é separada.

## Validação e recuperação

O comando validate.py imprime o caminho de result.json e o run_id. Confira ok, errors, config, tag, scene e renderers. Leia artifacts.report, contact, shots e pairs por vista e peça. Respeite os portões específicos mesmo com ok. Nível 4 é só desktop. --export exige a cena inicial correta e os templates compatíveis. Só sirva se artifacts.web listar arquivos novos. O histórico em build/validate/<p>/history.jsonl guarda métricas e comandos, sem congelar imagens.

```
python tools/session_report.py divine_triad --last 2
python tools/iterations.py save face_front --metrics <result.json> --key metrics.match.front.lines.face.f1 --mode max --preview <pair.png> --files <source.json> <generator.py>
python tools/iterations.py restore face_front
python tools/iterations.py restore face_front --apply
```

Use a chave real do resultado, min para erros, max para F1. Salve somente rodadas com evidência válida. Compare sempre a mesma câmera e etapa. Confira as demais vistas antes de aplicar. O diretório build/iterations contém as fontes, hashes, parâmetros, métricas e imagem de cada versão e best.json. A restauração guarda os arquivos anteriores em build/recovery e verifica os hashes. Regenere após restaurar. Para snapshots duráveis use snapshot e restore-snapshot com a mesma sintaxe de arquivos e imagem, sem métricas. Inclua todos os recursos mutáveis, respeite licenças e documente dependências no LEIAME.

## Prancha anatômica

`python tools/anatomy.py <malha.glb> --out build/anatomy/face [--spec medidas.json]` admite várias malhas. Gera cinco vistas ortográficas, normais, silhueta e iluminação calculada das normais, sem sombras projetadas. Vistas possíveis são front, profile, opposite, three_quarter e back. Somente inclua imagens realmente disponíveis. Exemplo ilustrativo de anotações para recortes alinhados com o mesmo aspecto, coordenadas x,y normalizadas a partir do canto superior esquerdo.

```json
{"references":{"front":"projetos/exemplo/frente.png"},
 "landmarks":{"front":{"reference":{"jaw_l":[0.2,0.7],"jaw_r":[0.8,0.7]},
 "render":{"jaw_l":[0.21,0.7],"jaw_r":[0.79,0.7]},
 "segments":{"jaw_width":["jaw_l","jaw_r"]}}}}
```

Os pontos são anotados manualmente por versão. O relatório mede distâncias normalizadas e comprimento renderizado dividido pelo observado. enclosed_gap_px conta espaços internos da silhueta e normal_change_p90 resume a variação das normais no interior. Compare apenas com o mesmo enquadramento e resolução. Uma vista inferida só indica coerência geométrica. Compare também espaços negativos, massas e transições de curvatura.
