import next from "eslint-config-next";

const config = [
  ...next,
  { ignores: ["design-tools/**", ".next/**", "node_modules/**", "scripts/**"] },
];

export default config;
