# Regras do Firestore — candidaturas

O fluxo da Etapa 2 grava candidaturas reais na coleção de topo `candidaturas`.
A empresa consulta apenas documentos cujo `empresaId` seja o próprio UID; o candidato consulta apenas documentos cujo `candidatoId` seja o próprio UID.

## Atenção antes de ativar

As regras atuais do Firestore não estão versionadas neste repositório. **Não substitua todas as regras do seu projeto por este exemplo sem antes preservar as regras existentes** para `usuarios`, `empresas` e `vagas`. Integre o bloco abaixo às regras atuais e publique pelo Firebase Console (Firestore Database → Regras).

## Bloco para integrar às regras existentes

```javascript
match /candidaturas/{candidaturaId} {
  function autenticado() {
    return request.auth != null;
  }

  function vagaExisteE pertenceAEmpresa() {
    return exists(/databases/$(database)/documents/vagas/$(request.resource.data.vagaId))
      && get(/databases/$(database)/documents/vagas/$(request.resource.data.vagaId)).data.empresaId
        == request.resource.data.empresaId;
  }

  allow create: if autenticado()
    && request.resource.data.candidatoId == request.auth.uid
    && request.resource.data.empresaId is string
    && request.resource.data.vagaId is string
    && vagaExisteE pertenceAEmpresa()
    && request.resource.data.status == 'Recebida'
    && request.resource.data.keys().hasOnly([
      'vagaId', 'empresaId', 'empresaNome',
      'candidatoId', 'nomeCandidato', 'emailCandidato',
      'telefoneCandidato', 'cidadeCandidato', 'profissaoCandidato',
      'escolaridadeCandidato', 'experienciaCandidato',
      'cargo', 'cidade', 'tipo', 'status',
      'criadoEm', 'atualizadoEm'
    ]);

  allow read: if autenticado()
    && (resource.data.candidatoId == request.auth.uid
      || resource.data.empresaId == request.auth.uid);

  allow update: if autenticado()
    && resource.data.empresaId == request.auth.uid
    && request.resource.data.diff(resource.data).affectedKeys()
      .hasOnly(['status', 'atualizadoEm'])
    && request.resource.data.status in [
      'Recebida', 'Em análise', 'Entrevista',
      'Aprovada', 'Não selecionada'
    ];

  allow delete: if false;
}
```

## Como conferir

1. Abra Firebase Console → projeto `emprego-facil-a1126` → Firestore Database → Regras.
2. Faça uma cópia das regras atuais antes de editar.
3. Integre o bloco `match /candidaturas/{candidaturaId}` dentro do `match /databases/{database}/documents` existente.
4. Preserve as regras atuais das coleções `usuarios`, `empresas` e `vagas`.
5. Publique e teste com duas contas distintas: um candidato e a empresa dona da vaga.

Sem publicar regras compatíveis, o Firestore pode bloquear a criação, a leitura ou a atualização das candidaturas. O site mostra uma mensagem de erro nesses casos.
