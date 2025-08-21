Aqui está a descrição funcional completa e clara do formulário Fluig, focada na perspectiva do usuário:

---

# Ficha de Inscrição FIART

## Objetivo

Este formulário tem como objetivo principal permitir que expositores(as) realizem sua inscrição para a FIART (Feira Internacional de Artesanato). Ele coleta dados de identificação do representante, informações detalhadas da empresa, preferências de participação e pagamento, e passa por um processo de avaliação interna para aprovação da inscrição.

## Seções e Campos

O formulário é dividido nas seguintes seções principais:

### IDENTIFICAÇÃO DO EXPOSITOR(A)

Esta seção coleta os dados pessoais do representante que está realizando a inscrição.

*   **Nome completo:** Campo de texto para o nome completo do representante. (Obrigatório)
*   **CPF:** Campo de texto para o CPF do representante, com máscara `000.000.000-00`. (Obrigatório, com validação de formato esperada)
*   **Data de nascimento:** Campo de texto para a data de nascimento, com máscara `dd/mm/aaaa`. (Obrigatório)
*   **Nº do Whatsapp:** Campo de texto para o número de telefone do Whatsapp, com máscara `(99) 99999-9999`. (Obrigatório)

### DADOS DA EMPRESA

Esta seção detalha as informações da empresa ou negócio do expositor(a).

*   **CNPJ:** Campo de texto para o CNPJ da empresa, com máscara `00.000.000/0000-00`. (Obrigatório, com validação de formato esperada)
*   **Nome da Empresa:** Campo de texto para o nome fantasia da empresa. (Obrigatório)
*   **Nº do SICAB (ARTESÃO):** Campo de texto para o número do SICAB, com máscara `RN.0000.0000000.00`. (Opcional, com validação de formato esperada)
*   **Validade da SICAB:** Campo de texto para a data de validade do SICAB, com máscara `dd/mm/aaaa`. (Opcional, com validação de formato esperada)
*   **Data de emissão SICAB:** Campo de texto para a data de emissão do SICAB, com máscara `dd/mm/aaaa`. (Opcional, com validação de formato esperada)
*   **CEP:** Campo de texto para o CEP da empresa, com máscara `00000-000`. (Obrigatório, com validação de formato esperada)
*   **UF:** Campo de texto para o estado (UF) da empresa. (Obrigatório, Somente Leitura, preenchido automaticamente)
*   **Cidade:** Campo de texto para a cidade da empresa. (Obrigatório, Somente Leitura, preenchido automaticamente)
*   **Bairro:** Campo de texto para o bairro da empresa. (Obrigatório, Somente Leitura, preenchido automaticamente)
*   **Logradouro:** Campo de texto para o logradouro (rua/avenida) da empresa. (Obrigatório, Somente Leitura, preenchido automaticamente)
*   **Nº do Whatsapp:** Campo de texto para o número de telefone do Whatsapp da empresa, com máscara `(99) 99999-9999`. (Obrigatório)
*   **Email:** Campo de texto para o e-mail da empresa, com formato `email@email.com`. (Obrigatório, com validação de formato esperada)
*   **Site:** Campo de texto para o site da empresa, com formato `http://www.site.com.br`. (Opcional, com validação de formato esperada)
*   **Instagram:** Campo de texto para o perfil do Instagram da empresa. (Opcional, com validação de formato esperada)
*   **Conte sobre seu negócio:** Área de texto para uma descrição detalhada do que a empresa faz. (Obrigatório)

### ANEXOS

Esta seção informa o usuário sobre como anexar documentos.

*   **Atenção:** Uma mensagem de alerta informa que os anexos devem ser adicionados através da aba "Anexos" padrão do Fluig, localizada no canto superior direito da tela da solicitação.

### Tipologia

Esta seção exibe a tipologia para a qual o expositor(a) deseja concorrer.

*   **Para qual tipologia você quer concorrer?:** Campo de texto. (Somente Leitura, preenchido automaticamente ou em etapa anterior)

### FORMA DE PAGAMENTO

Esta seção exibe a forma de pagamento escolhida.

*   **Qual melhor forma de pagamento do valor da contrapartida?:** Campo de texto. (Somente Leitura, preenchido automaticamente ou em etapa anterior)

### CONFIRMAÇÃO

Esta seção exibe a confirmação de leitura do edital.

*   **Você leu o edital?:** Campo de texto. (Somente Leitura, preenchido automaticamente ou em etapa anterior)

### APROVAÇÃO DA SOLICITAÇÃO (Visível apenas para o responsável pela Homologação)

Esta seção é utilizada para a análise e aprovação da inscrição.

*   **Solicitação aprovada?:** Opções de rádio:
    *   **Sim:** Aprova a solicitação.
    *   **Não, enviar para ajuste pelo solicitante:** Reprova a solicitação e a envia de volta para o expositor(a) fazer ajustes.
    *   **Cancelar solicitação e avisar ao solicitante:** Cancela a solicitação.
*   **Justificativa para não aprovação:** Área de texto para detalhar o motivo da reprovação. (Visível apenas se "Não" ou "Cancelar" for selecionado na aprovação)
*   **Escolha os avaliadores:** Dropdowns para selecionar até três avaliadores. (Visível apenas se "Sim" for selecionado na aprovação)
    *   **Avaliador 1, Avaliador 2, Avaliador 3:** Dropdowns para selecionar usuários do sistema.
*   **Avaliação da Coordenação:**
    *   **Primeira participação em Feira com o apoio do SEBRAE:** Opções de rádio "Sim" ou "Não". (Pontuação: 0 ou 10 pontos)
    *   **Participação na estratégia de atendimento do SEBRAE RN:** Campo de texto para pontuação. (Pontuação: de 1 a 10 pontos)

### Avaliador 1, Avaliador 2, Avaliador 3 (Visíveis apenas para o respectivo avaliador)

Cada seção de avaliador permite que o avaliador atribuído pontue a inscrição.

*   **Originalidade e Criatividade:** Campo de texto para pontuação. (Pontuação: de 1 a 10 pontos)
*   **Viabilidade Comercial:** Campo de texto para pontuação. (Pontuação: de 1 a 10 pontos)
*   **Identidade Cultural:** Campo de texto para pontuação. (Pontuação: de 1 a 10 pontos)
*   **Apresentação:** Campo de texto para pontuação. (Pontuação: de 1 a 10 pontos)
*   **Comentários:** Área de texto para comentários adicionais do avaliador.

## Comportamentos e Regras

*   **Preenchimento Automático de Endereço:** Ao preencher o campo "CEP", os campos "UF", "Cidade", "Bairro" e "Logradouro" são preenchidos automaticamente.
*   **Validações de Formato:** Campos como CPF, CNPJ, SICAB, datas, e-mail, site e Instagram possuem validações de formato específicas para garantir a entrada correta dos dados.
*   **Validação de Pontuação:** Os campos de pontuação para os avaliadores (Originalidade e Criatividade, Viabilidade Comercial, Identidade Cultural, Apresentação) aceitam apenas valores numéricos entre 1 e 10.
*   **Visibilidade Condicional:**
    *   A seção "APROVAÇÃO DA SOLICITAÇÃO" é visível apenas na etapa de Homologação da Inscrição.
    *   As seções "Avaliador 1", "Avaliador 2" e "Avaliador 3" são visíveis apenas para o respectivo avaliador na sua etapa de avaliação.
    *   Dentro da seção "APROVAÇÃO DA SOLICITAÇÃO":
        *   O campo "Justificativa para não aprovação" é exibido somente se a opção "Não, enviar para ajuste pelo solicitante" ou "Cancelar solicitação e avisar ao solicitante" for selecionada.
        *   As opções "Escolha os avaliadores" e "Avaliação da Coordenação" são exibidas somente se a opção "Sim" for selecionada.
*   **Campos Somente Leitura:** Após a etapa inicial de preenchimento pelo expositor(a), a maioria dos campos de dados do expositor(a) e da empresa se tornam somente leitura nas etapas subsequentes do workflow, garantindo que as informações não sejam alteradas indevidamente. Os campos de "Tipologia", "Forma de Pagamento" e "Você leu o edital?" são sempre somente leitura, indicando que são preenchidos por outro mecanismo ou em uma etapa anterior não visível no formulário.
*   **Valores Padrão:** Os campos ocultos `txt_valor` e `txt_cielo` são preenchidos automaticamente com os valores "300,00" e "30000", respectivamente, o que pode indicar um valor de contrapartida fixo para a inscrição.

## Integrações de Dados (Datasets)

*   **Dataset `colleague`:** Utilizado para popular os campos de seleção dos avaliadores (`escolherAval1`, `escolherAval2`, `escolherAval3`). Este dataset fornece uma lista de usuários ativos do Fluig, permitindo que o responsável pela homologação escolha os avaliadores para a inscrição.
*   **Serviço REST `crypto`:** O formulário interage com um serviço REST personalizado do Fluig (`/fluighub/rest/service/execute/crypto`) para realizar a encriptação de dados, provavelmente do ID do processo (`fluigId`). Isso é uma medida de segurança interna para o controle do processo.
*   **Integração Implícita de CEP:** Embora não haja código JavaScript explícito para a consulta de CEP, o comportamento de preenchimento automático dos campos de endereço sugere uma integração com um serviço de consulta de CEP (como ViaCEP ou similar), que pode ser implementado via Fluig Dataset ou API externa.

## Tabelas

Não foram identificadas tabelas pai-filho na estrutura HTML e nos scripts fornecidos. As classes CSS como `add_div_filho_areas` e `excluir_item` sugerem que tal funcionalidade poderia existir em outras partes do sistema ou em versões anteriores/futuras do formulário, mas não estão presentes no escopo analisado.

## Workflow e Modos

O formulário se adapta dinamicamente às diferentes etapas do fluxo de trabalho (workflow), alterando a visibilidade e a editabilidade dos campos.

*   **Atividades Identificadas:**
    *   `inicio` (4): Início do processo, provavelmente o preenchimento inicial pelo expositor(a).
    *   `homologarInscricao` (12): Etapa de homologação da inscrição.
    *   `avaliador1` (31): Etapa de avaliação pelo Avaliador 1.
    *   `avaliador2` (33): Etapa de avaliação pelo Avaliador 2.
    *   `avaliador3` (35): Etapa de avaliação pelo Avaliador 3.
    *   `corrigirInscricao` (57): Etapa de correção da inscrição pelo expositor(a) após reprovação.
    *   `reprovado` (27): Processo finalizado como reprovado.
    *   `cancelado` (68): Processo finalizado como cancelado.
    *   `finalizado` (48): Processo finalizado com sucesso.

*   **Modos de Interação por Atividade:**
    *   **Início (`inicio` - 4) e Correção (`corrigirInscricao` - 57):**
        *   O expositor(a) preenche todas as seções de "IDENTIFICAÇÃO DO EXPOSITOR(A)" e "DADOS DA EMPRESA".
        *   As seções de "APROVAÇÃO DA SOLICITAÇÃO" e "Avaliador X" estão ocultas.
        *   Todos os campos de entrada de dados são editáveis.
    *   **Homologação da Inscrição (`homologarInscricao` - 12):**
        *   Os campos de "IDENTIFICAÇÃO DO EXPOSITOR(A)" e "DADOS DA EMPRESA" tornam-se somente leitura.
        *   A seção "APROVAÇÃO DA SOLICITAÇÃO" é exibida.
        *   O responsável pela homologação deve decidir se a solicitação é aprovada, reprovada para ajuste ou cancelada.
        *   Se aprovada, deve selecionar os três avaliadores nos respectivos dropdowns.
        *   Se reprovada ou cancelada, deve preencher a justificativa.
        *   Os campos de "Avaliação da Coordenação" são preenchidos nesta etapa.
        *   As seções "Avaliador X" permanecem ocultas.
    *   **Avaliador 1 (`avaliador1` - 31), Avaliador 2 (`avaliador2` - 33), Avaliador 3 (`avaliador3` - 35):**
        *   Os campos de "IDENTIFICAÇÃO DO EXPOSITOR(A)" e "DADOS DA EMPRESA" permanecem somente leitura.
        *   A seção "APROVAÇÃO DA SOLICITAÇÃO" é ocultada.
        *   Apenas a seção correspondente ao avaliador atual (ex: "Avaliador 1" para a atividade 31) é exibida e seus campos de pontuação e comentários são editáveis.
        *   Todos os campos de pontuação e comentários do avaliador são obrigatórios.
    *   **Reprovado (`reprovado` - 27), Cancelado (`cancelado` - 68), Finalizado (`finalizado` - 48):**
        *   O formulário provavelmente se torna totalmente somente leitura, exibindo todas as informações preenchidas e as avaliações, sem permitir novas edições.

## Anexos

Conforme indicado no formulário, os anexos relacionados à inscrição não são carregados diretamente no corpo do formulário. Em vez disso, o usuário deve utilizar a funcionalidade padrão de anexos do Fluig, acessível através da aba "Anexos" localizada no canto superior direito da tela da solicitação. Isso garante que todos os documentos de suporte sejam gerenciados de forma centralizada pelo sistema.

---