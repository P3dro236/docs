import sonarjs from "eslint-plugin-sonarjs";
export default [{ files: ["**/*.js"], plugins: { sonarjs }, rules: { complexity: ["error", 10], "sonarjs/cognitive-complexity": ["error", 15] } }];
