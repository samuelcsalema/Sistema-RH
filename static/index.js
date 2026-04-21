document.getElementById('formSalario').addEventListener('submit', function(event) {
    const turmas = document.getElementsByName('turmas')[0].value;
    const turmas80 = document.getElementsByName('turmas_80')[0].value;
    if (turmas < 0 || turmas80 < 0) {
        alert("O número de turmas não pode ser negativo!");
        event.preventDefault();
        return;
    }
    document.querySelector('.formulario').classList.add('hidden');
});

function Voltar() {
    document.querySelector('.formulario').classList.remove('hidden');
    document.querySelector('.contracheque').classList.add('hidden');
    document.querySelector('.voltar').classList.add('hidden');
}