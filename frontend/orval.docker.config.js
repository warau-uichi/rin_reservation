module.exports = {
  api: {
    output: {
      mode: 'split',
      target: 'src/api/generated.ts',
      schemas: 'src/api/model',
      client: 'react-query',
      mock: false,
      override: {
        mutator: {
          path: 'src/api/client.ts',
          name: 'customInstance',
        },
      },
    },
    input: {
      target: 'http://backend:8000/api/schema/',
    },
  },
};