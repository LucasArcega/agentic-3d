# Plano de criação: <peça>

## 1. Ficha
| Campo | Valor |
|---|---|
| Projeto | `projetos/<p>/` |
| Referência | `modelos/<peca>.ref.<ext>` (+ outras vistas) |
| Nível de realismo | 4 · ultra-realista, look Octane render |
| O que é | <objeto, época/estilo, função> |
| Escala | <altura/largura/profundidade totais em m> · <de onde veio: medida conhecida ou estimativa> |
| Régua | <objeto e medida: ex. escada 9 m = 178 px no topo> (a mesma em todo o plano) |
| Câmera | posição (x, y, z), alvo (x, y, z), fov vertical — de `plan_check.py --fit-camera` (IoU médio …) |
| Vista da imagem | <o que não aparece (costas, base, interior)> |
| Geometria | `<peca>.plano.json` (fonte da verdade das caixas; tabelas da §3 geradas com `plan_check.py --write`) |

### Produção por modelo

Preencha também production no JSON. Cada linha representa uma fonte editável e sua entrega. Identifique as vistas inferidas separadamente.

| Modelo | Categoria | Técnica | Fonte | Saída | Depende de | Vistas observadas | Verificações |
|---|---|---|---|---|---|---|---|

## 2. Silhueta e proporções
- Caixa total (Sculta, m): x <largura> · y <profundidade> · z <altura>. Origem: <centro da base>.
- Razões principais tiradas da imagem (ex.: altura do corpo / altura total = 0,62).
- Linhas de força, simetrias e onde a simetria **quebra**.

## 3. Decomposição (partes → subpartes → detalhes)
Caixas das partes principais: geradas do JSON (não editar entre os marcadores). Quantidade sempre contada na imagem.

<!-- parts:begin -->
<!-- parts:end -->

### Detalhes (à mão, IDs filhos das partes do JSON)
| ID | Elemento | Forma / primitiva Sculta | Dimensões (m) | Posição (Sculta, m) | Qtd | Material | Chanfro/raio | Onde na imagem (px) |
|---|---|---|---|---|---|---|---|---|

## 4. Materiais e superfícies (PBR)
Uma subseção por material.

### <nome da biblioteca ou "novo: ...">
- Usado em: <IDs>
- Cor base (faixa, hex) e variação dentro da superfície (manchas, gradiente, desbotado)
- Rugosidade (faixa) e onde varia · Metálico · IOR
- Relevo: normal/altura (escala do padrão em cm: poros, veios, trama, ripas, junta)
- Ópticas: SSS / translucência / clearcoat / anisotropia / emissão (se houver)
- Resolução de textura que o detalhe pede · fonte (Poly Haven `<id>` / gerada em `tools/` / biblioteca)

## 5. Imperfeições e história
| ID alvo | Tipo (lasca, amassado, risco, sujeira em cavidade, borda gasta, oxidação, umidade, rachadura, deformação) | Onde exatamente | Tamanho / intensidade |
|---|---|---|---|

## 6. Detalhes pequenos e junções
Parafusos, rebites, costuras, dobradiças, gravações, etiquetas, emendas e folgas entre peças (medida da folga),
cada um com ID da seção 3.

## 7. Aparência de referência (para avaliar, não para a cena)
Luz, céu/HDRI, exposição, profundidade de campo e pós do "look Octane" que a imagem sugere, e qual preset da
pipeline mais se aproxima (`shared/studio.tscn`, `shared/outdoor_<clima>.tscn`).

## 8. Ordem de construção no Sculta
1. Bloco da silhueta (P1…), checar proporções contra a seção 2.
2. Subpartes…
3. Chanfros/raios…
4. Detalhes pequenos…
5. Materiais `mat("...")` por parte.

## 9. Cobertura (imagem → plano)
| # | Visto na imagem (recorte + região) | Coberto em (seção / ID) |
|---|---|---|

## 10. Suposições e partes não visíveis
O que foi inferido (costas, base, escala) e por quê.

## 11. Fora do plano (decidido)
| Item apontado | Por que fica fora |
|---|---|

## 12. Histórico de verificação
| Loop | Modo | plan_check | Veredito | Altas / médias / baixas | Entrou no plano | Decidido fora |
|---|---|---|---|---|---|---|
