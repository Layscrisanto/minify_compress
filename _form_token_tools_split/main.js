$(function () {
    $("#tabs").tabs();

    $('input[name=aprovacao]').on("change", function () {
        $('input[name=aprovacao]:checked').val() === "sim" ? $("#observacao").hide() : $("#observacao").show()
        $("#observacoes").val('')
    });

    let infoDataProdServ = transformaInputServicoeProdutoemObjeto();
    iniciaDatatableServicoseProdutos(infoDataProdServ);

    let atualizacao = $('input[name="stsRmSolicitacao"]').val();
    let pnlAtualizacao = document.getElementById('pnlAtualizacaoCadastro');
    if (atualizacao === 'atualizacao') {
        pnlAtualizacao.style.display = 'block';
    } else {
        pnlAtualizacao.style.display = 'none';
    }

    let pis = document.getElementById('retencaoPIS');
    let iss = document.getElementById('retencaoISS');
    let inativarContas = document.getElementById('inativarContas');
    let campoIss = document.getElementById("iss")
    inativarContas.checked ? inativarContas.value = 1 : inativarContas.value = 0;
    pis.checked ? pis.value = 1 : pis.value = 0;
    iss.checked ? iss.value = 1 : iss.value = 0;
    iss.checked ? campoIss.value = 1 : campoIss.value = 0;

    let tipoPessoa = document.getElementById("tipoPessoa").value || document.getElementById("tipoPessoa").innerText;
    if (tipoPessoa === 'Pessoa Física') {
        tipoPessoa = 'F'
    } else if (tipoPessoa === 'Pessoa Jurídica') {
        tipoPessoa = 'J'
    }

    if (tipoPessoa === 'Pessoa Física' || tipoPessoa === 'F') {
        selecionaTipoPessoa('pessoaFisicaFm', true);
        selecionaTipoPessoa('pessoaJuridicaFm', false);
        $('#cnpjcpf').text('CPF')
    } else if (tipoPessoa === 'Pessoa Jurídica' || tipoPessoa === 'J') {
        selecionaTipoPessoa('pessoaFisicaFm', false);
        selecionaTipoPessoa('pessoaJuridicaFm', true);
        $('input[name="nomeFantasia"]').val($('input[name="razaoSocial"]').val());
        $('#cnpjcpf').text('CNPJ')
    }

    setCodigoReceita();
    setStatusIntegracao();
    setDescricaoConta();
    transfomaSpansDaPaginaEmInput();

    $('#ibConta').attr("readonly", "readonly"); 
    $('#ibDescricao').attr("readonly", "readonly"); 
    $('#formaPagamento').attr("readonly", "readonly");
});


function selecionaTipoPessoa(selector, open) {
    let divs = document.getElementsByClassName(selector);
    for (let div of divs) {
        div.style.display = open ? 'block' : 'none';
    }
}

function setCodigoReceita() {
    if ($('#tipoPessoa').val() === 'F') {
        $("#codigoReceitapf").val('0588');
    } else if ($('#optanteSimples').val() == '1') {
        $("#codigoReceita").val('1708C');
    } else if ($('#optanteSimples').val() == '0' && !($('#retencaoISS').is(':checked'))) {
        $("#codigoReceita").val('1708');
    }
}

function setDescricaoConta(force = false) {
    const ibDescricao = htmlOrVal("ibDescricao")
    if (!force && ibDescricao.length > 0) {
        if (ibDescricao.length > 40) {
            alert('Atenção! O campo descrição da conta em dados bancários deve ser no máximo 40 caracteres.');
        }
        return;
    }
    let descricao;
    const formaPagamento = $('select[name="formaPagamento"]').val();
    if (formaPagamento == 'R') {
        descricao = 'Ordem de Pagamento';
    } else if (formaPagamento == 'I') {
        descricao = 'Boleto de Pagamento';
    } else {
        const agencia = $('input[name="ibAgencia"]').val() || document.getElementsByName("ibAgencia")[0].innerText;
        const conta = $('input[name="ibConta"]').val() || document.getElementsByName("ibConta")[0].innerText;
        descricao = 'AG.: ' + agencia + ' CC.: ' + conta;
    }
    if (descricao.length > 40) {
        alert('Atenção! O campo descrição da conta em dados bancários deve ser no máximo 40 caracteres.');
    }
    $('input[name="ibDescricao"]').val(descricao);
}

function setStatusIntegracao() {
    processStatusIntegracao('RmFornecedor');
    processStatusIntegracao('RmDadosBancarios');
    processStatusIntegracao('RmTributacao');
    const cfoFornecedorRM = $('input[name=cfoFornecedorRM]').val();
    const idFornecedorRM = $('input[name=idFornecedorRM]').val();
    const stsRmFornecedor = $('input[name="stsRmFornecedor"]').val();
}

function processStatusIntegracao(integracao) {
    let status = document.getElementsByName('sts' + integracao)[0].value;
    let resInt = document.getElementsByName('sts' + integracao + 'Obs')[0].value;
    let label = document.getElementById('lbl' + integracao);
    if (status == '1') {
        label.className = 'alert alert-success alertIntegracaoRM';
        label.innerText = 'Sucesso';
    } else if (status == '0' && resInt.length > 0) {
        label.className = 'alert alert-danger alertIntegracaoRM';
        label.innerText = 'Erro';
        let erro = document.getElementsByName('sts' + integracao + 'Obs')[0].value;
        label.title = erro;
        label.addEventListener('click', function () {
            alert(erro);
        });
    } else {
        if (status == '0' && (resInt.length == 0 || !resInt)) {
            $('#pnlAtualizacaoCadastro').show();
        }
        label.className = 'alert alert-info alertIntegracaoRM';
        label.innerText = 'Não processado';
    }
}

function transformaInputServicoeProdutoemObjeto() {
    let servicos = JSON.parse(htmlOrVal("servicos"))
    let produtos = JSON.parse(htmlOrVal("produtos"))
    
    let objetoServeProd = [];

    if (servicos.length === produtos.length) {
        for (let a = 0; a < servicos.length; a++)
        objetoServeProd.push({"servicos": servicos[a], "produtos": produtos[a]});
    }

    return objetoServeProd
}

function iniciaDatatableServicoseProdutos(data) {
        FLUIGC.datatable('#tabelaServProd', {
        dataRequest: data,
        renderContent: ['servicos', 'produtos'],
        header: [
            {'title': 'Serviços'},
            {'title': 'Produtos'}
        ],
        search: {
            enabled: false
        },
        navButtons: {
            enabled: false
        }
    }, function (err, data) {
    });
}

function mensagemPadraoObservacao(choosen) {
    if (choosen === "dadosbancarios") {
        $("#observacoes").val("Dados bancários divergentes do comprovante - \"Comprovante de domicílio bancário não indica vínculo com o CNPJ a ser cadastrado.\n" +
            "Favor refazer a solicitação indicando dados bancários da Pessoa Jurídica e anexar comprovante desta.\"")
    }
    if (choosen === "comprovantebancario") {
        $("#observacoes").val("Não consta comprovante bancário - \"Comprovante de domicílio bancário não anexado.\n" +
            "Favor refazer a solicitação anexando comprovante (ex.: cópia de cheque, cabeçalho de extrato, print de gerenciador) onde demonstre os dados bancários e a titularidade da conta.\"")
    }
    if (choosen === "pisnaoinformado") {
        $("#observacoes").val("PIS não informado corretamente - É obrigatória a informação do número do PIS/PASEP. Favor refazer a solicitação preenchendo corretamente o campo.\"")
    }
}

function htmlOrVal(campo) {
    let fieldStatus = $(`#${campo}`);
    fieldStatus = getMode() === "VIEW" ? fieldStatus.html() : fieldStatus.val();
    return fieldStatus;
}

// function transfomaSpansDaPaginaEmInput() {
//     $('[name=form] span[name]').each(function () {
//         if ($(this).attr("style") == "display: none") return;
//         const name = $(this).attr('name');
//         const text = $(this).text();
//         const id = $(this).attr('id');
//         const input = $('<input>').attr({
//             type: 'text',
//             readonly: true,
//             value: text,
//             id: id,
//             name: name
//         }).addClass("form-control");
//         $(this).replaceWith(input);
//     });
// }
