import next from "eslint-config-next";

const config = [
  ...next,
  { ignores: ["design-tools/**", ".next/**", ".next-api/**", ".next-build/**", "test-results*/**", "node_modules/**", "scripts/**"] },
];

export default config;
