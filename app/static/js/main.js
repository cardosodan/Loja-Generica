/**
 * JavaScript puro (sem frameworks) do template.
 * Responsavel por:
 *   1. Abrir/fechar o menu mobile (hamburguer) do cabecalho publico.
 *   2. Pedir confirmacao antes de acoes destrutivas (excluir produto).
 *   3. Fechar automaticamente as mensagens de aviso (flash messages).
 */

document.addEventListener("DOMContentLoaded", function () {
  // --- Menu mobile (hamburguer) ---
  var botaoMenu = document.getElementById("btn-menu");
  var menuPrincipal = document.getElementById("menu-principal");

  if (botaoMenu && menuPrincipal) {
    botaoMenu.addEventListener("click", function () {
      var estaAberto = menuPrincipal.classList.toggle("aberto");
      botaoMenu.setAttribute("aria-expanded", estaAberto ? "true" : "false");
    });
  }

  // --- Confirmacao antes de acoes destrutivas ---
  // Qualquer formulario com o atributo data-confirm="mensagem" pede
  // confirmacao ao usuario antes de enviar (usado no botao "Excluir").
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (evento) {
      var mensagem = form.getAttribute("data-confirm") || "Tem certeza?";
      if (!window.confirm(mensagem)) {
        evento.preventDefault();
      }
    });
  });

  // --- Fecha as mensagens (flash messages) automaticamente apos alguns segundos ---
  document.querySelectorAll(".alerta").forEach(function (alerta) {
    setTimeout(function () {
      alerta.style.transition = "opacity 0.4s ease";
      alerta.style.opacity = "0";
      setTimeout(function () {
        alerta.remove();
      }, 400);
    }, 6000);
  });

  // --- Checkout: so mostra o campo "troco para" quando o pagamento e em dinheiro ---
  var campoFormaPagamento = document.getElementById("campo-forma-pagamento");
  var grupoTroco = document.getElementById("grupo-troco");

  if (campoFormaPagamento && grupoTroco) {
    var atualizarVisibilidadeTroco = function () {
      grupoTroco.style.display = campoFormaPagamento.value === "dinheiro" ? "block" : "none";
    };
    campoFormaPagamento.addEventListener("change", atualizarVisibilidadeTroco);
    atualizarVisibilidadeTroco();
  }

  // --- Mascaras de preenchimento (telefone e CEP) ---
  // Qualquer input com data-mascara="telefone|cep" e formatado sozinho
  // enquanto o usuario digita, sem depender de nenhuma biblioteca externa.
  var formatarTelefoneBR = function (valor) {
    var digitos = valor.replace(/\D/g, "").slice(0, 11);
    if (digitos.length === 0) {
      return "";
    }
    var ddd = digitos.slice(0, 2);
    var resto = digitos.slice(2);
    if (digitos.length <= 2) {
      return "(" + ddd;
    }
    if (resto.length <= 4) {
      return "(" + ddd + ") " + resto;
    }
    if (digitos.length <= 10) {
      // numero fixo: (DD) NNNN-NNNN
      return "(" + ddd + ") " + resto.slice(0, 4) + "-" + resto.slice(4);
    }
    // celular: (DD) NNNNN-NNNN
    return "(" + ddd + ") " + resto.slice(0, 5) + "-" + resto.slice(5);
  };

  var formatarCepBR = function (valor) {
    var digitos = valor.replace(/\D/g, "").slice(0, 8);
    if (digitos.length <= 5) {
      return digitos;
    }
    return digitos.slice(0, 5) + "-" + digitos.slice(5);
  };

  var mascaras = { telefone: formatarTelefoneBR, cep: formatarCepBR };
  Object.keys(mascaras).forEach(function (nome) {
    document.querySelectorAll("input[data-mascara='" + nome + "']").forEach(function (input) {
      input.setAttribute("inputmode", "numeric");
      // Formata tambem um valor ja preenchido de inicio (ex: numero padrao
      // do entregador vindo das Configuracoes), nao so o que for digitado.
      if (input.value) {
        input.value = mascaras[nome](input.value);
      }
      input.addEventListener("input", function () {
        input.value = mascaras[nome](input.value);
      });
    });
  });

  // --- CEP: assim que os 8 digitos sao preenchidos, busca rua/bairro
  // automaticamente (ViaCEP, API publica e gratuita, sem chave de acesso) e
  // preenche os campos correspondentes -- o cliente so digita o numero da
  // casa e o complemento depois disso. Falha (CEP invalido, sem internet,
  // ViaCEP fora do ar) e sempre silenciosa: o CEP e so uma conveniencia, o
  // cliente continua podendo preencher rua/bairro na mao normalmente.
  var campoCep = document.querySelector("input[data-mascara='cep']");
  if (campoCep) {
    var ultimoCepBuscado = "";
    campoCep.addEventListener("input", function () {
      var digitos = campoCep.value.replace(/\D/g, "");
      if (digitos.length !== 8 || digitos === ultimoCepBuscado) {
        return;
      }
      ultimoCepBuscado = digitos;

      fetch("https://viacep.com.br/ws/" + digitos + "/json/")
        .then(function (resposta) { return resposta.json(); })
        .then(function (dados) {
          if (!dados || dados.erro) {
            return;
          }
          var campoEndereco = document.getElementById("endereco");
          var campoBairro = document.getElementById("bairro");
          var campoNumero = document.getElementById("numero");

          if (campoEndereco && dados.logradouro) {
            campoEndereco.value = dados.logradouro;
          }
          if (campoBairro && dados.bairro) {
            campoBairro.value = dados.bairro;
          }
          // Depois de preencher rua/bairro sozinho, manda o foco pro numero
          // da casa -- e o proximo dado que so o cliente sabe.
          if (campoNumero) {
            campoNumero.focus();
          }
        })
        .catch(function () {
          // Sem internet ou ViaCEP fora do ar: nao faz nada, formulario
          // continua preenchivel na mao normalmente.
        });
    });
  }

  // --- Admin > detalhe do pedido: enviar tudo pro entregador no WhatsApp ---
  var btnEnviarEntregador = document.getElementById("btn-enviar-entregador");
  var campoNumeroEntregador = document.getElementById("numero-entregador");

  if (btnEnviarEntregador && campoNumeroEntregador) {
    btnEnviarEntregador.addEventListener("click", function () {
      var digitos = campoNumeroEntregador.value.replace(/\D/g, "");
      if (digitos.length < 10) {
        window.alert("Digite o numero do entregador (com DDD) antes de enviar.");
        campoNumeroEntregador.focus();
        return;
      }
      if (digitos.indexOf("55") !== 0) {
        digitos = "55" + digitos;
      }
      var mensagem = window.MENSAGEM_ENTREGADOR || "";
      var url = "https://wa.me/" + digitos + "?text=" + encodeURIComponent(mensagem);
      window.open(url, "_blank", "noopener");
    });
  }

  // --- Preview da imagem antes de enviar o formulario (produto/logo/banner) ---
  document.querySelectorAll("input[type='file'][data-preview]").forEach(function (input) {
    input.addEventListener("change", function () {
      var alvoId = input.getAttribute("data-preview");
      var alvo = document.getElementById(alvoId);
      if (!alvo || !input.files || !input.files[0]) {
        return;
      }
      var leitor = new FileReader();
      leitor.onload = function (evento) {
        alvo.src = evento.target.result;
        alvo.style.display = "block";
      };
      leitor.readAsDataURL(input.files[0]);
    });
  });
});
