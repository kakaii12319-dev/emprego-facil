# Proteção de empresas e vagas — Emprego Fácil

## Como funciona a aprovação

- Qualquer pessoa pode solicitar cadastro como empresa, mas a conta nasce com `aprovada: false`.
- A empresa informa nome, CNPJ, telefone, cidade e ramo de atividade.
- A equipe do Emprego Fácil confere o CNPJ e os dados fora do site.
- Somente a equipe, pelo Firebase Console com acesso administrativo ao projeto, altera `aprovada` para `true` e `statusVerificacao` para `"aprovada"`.
- A conta da empresa não pode alterar esses dois campos pelas telas do site.
- O site público mostra somente vagas com `empresaAprovada: true`; vagas antigas e demonstrativas deixam de aparecer.

**Importante:** exigir um CNPJ no formulário não comprova que a empresa é legítima. A conferência manual é indispensável. Não dê acesso de Editor/Proprietário do Firebase a empresas cadastradas.

## Regras completas para o estado atual do Emprego Fácil

Estas regras preservam as coleções atuais e adicionam a trava de aprovação. Confira o conteúdo atual no Firebase antes de publicar.

```javascript
rules_version = '2';

service cloud.firestore {
  match /databases/{database}/documents {

    function autenticado() {
      return request.auth != null;
    }

    function empresaAprovada(empresaId) {
      return exists(/databases/$(database)/documents/empresas/$(empresaId))
        && get(/databases/$(database)/documents/empresas/$(empresaId)).data.get('aprovada', false) == true;
    }

    match /usuarios/{userId} {
      allow create, read, update, delete:
        if autenticado() && request.auth.uid == userId;

      match /candidaturas/{candidaturaId} {
        allow read, write:
          if autenticado() && request.auth.uid == userId;
      }
    }

    match /empresas/{empresaId} {
      allow create:
        if autenticado()
        && request.auth.uid == empresaId
        && request.resource.data.get('aprovada', false) == false
        && request.resource.data.get('statusVerificacao', 'pendente') == 'pendente';

      allow read:
        if autenticado() && request.auth.uid == empresaId;

      allow update:
        if autenticado()
        && request.auth.uid == empresaId
        && request.resource.data.get('aprovada', false) == resource.data.get('aprovada', false)
        && request.resource.data.get('statusVerificacao', 'pendente') == resource.data.get('statusVerificacao', 'pendente')
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly([
          'nome', 'cnpj', 'telefone', 'cidade', 'setor',
          'descricao', 'email', 'uid', 'atualizadoEm'
        ]);

      allow delete: if false;
    }

    match /vagas/{vagaId} {
      allow read: if true;

      allow create:
        if autenticado()
        && request.resource.data.empresaId == request.auth.uid
        && request.resource.data.empresaAprovada == true
        && empresaAprovada(request.auth.uid);

      allow update:
        if autenticado()
        && resource.data.empresaId == request.auth.uid
        && empresaAprovada(request.auth.uid)
        && request.resource.data.empresaId == resource.data.empresaId
        && request.resource.data.empresaAprovada == true;

      allow delete:
        if autenticado()
        && resource.data.empresaId == request.auth.uid;
    }

    match /candidaturas/{candidaturaId} {
      allow create:
        if autenticado()
        && request.resource.data.candidatoId == request.auth.uid
        && request.resource.data.empresaId is string
        && request.resource.data.vagaId is string
        && get(/databases/$(database)/documents/vagas/$(request.resource.data.vagaId)).data.empresaId == request.resource.data.empresaId
        && get(/databases/$(database)/documents/vagas/$(request.resource.data.vagaId)).data.empresaAprovada == true
        && empresaAprovada(request.resource.data.empresaId);

      allow read:
        if autenticado()
        && (
          resource.data.candidatoId == request.auth.uid
          || resource.data.empresaId == request.auth.uid
        );

      allow update:
        if autenticado()
        && resource.data.empresaId == request.auth.uid
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['status', 'atualizadoEm'])
        && request.resource.data.diff(resource.data).affectedKeys().hasAny(['status'])
        && request.resource.data.status in [
          'Recebida',
          'Em análise',
          'Entrevista',
          'Aprovada',
          'Não selecionada'
        ];

      allow delete:
        if autenticado()
        && resource.data.candidatoId == request.auth.uid;
    }
  }
}
```

## Aprovar uma empresa manualmente

1. Abra Firebase Console → Firestore Database → Dados.
2. Abra a coleção `empresas` e localize o documento pelo UID da empresa.
3. Confira o CNPJ e os dados da empresa em fonte confiável.
4. Só depois da conferência, edite o documento e defina:
   - `aprovada` = booleano `true`
   - `statusVerificacao` = string `"aprovada"`
5. Não altere o UID do documento.

Para reprovar ou suspender uma empresa, defina `aprovada` como booleano `false` e `statusVerificacao` como `"reprovada"` ou `"suspensa"`.

## Atenção ao publicar

A aprovação feita no Console é uma ação administrativa. As regras impedem que a própria empresa mude os campos de aprovação pelo site. O código do site não substitui a conferência real do CNPJ.

Antes de publicar as regras, teste com:
- uma conta de candidato;
- uma conta de empresa pendente;
- uma empresa aprovada manualmente.

A conta pendente não deve conseguir criar vaga, nem mesmo por uma chamada direta ao Firestore.
