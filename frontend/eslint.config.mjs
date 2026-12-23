import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";
import prettierRecommended from "eslint-plugin-prettier/recommended";
import stylistic from "@stylistic/eslint-plugin";
import nextVitals from "eslint-config-next/core-web-vitals";

const eslintConfig = [
    {
        ignores: [
            "node_modules/**",
            "dist/**",
            ".next/**",
            "next-env.d.ts",
            "coverage/**",
            "**/*.min.js",
            "**/*.postcss",
        ],
    },
    ...nextVitals,
    js.configs.recommended,
    ...tseslint.configs.recommended,
    {
        files: ["**/*.{js,mjs,cjs,ts,tsx,jsx}"],
        languageOptions: {
            ecmaVersion: "latest",
            sourceType: "module",
            globals: {
                ...globals.browser,
                ...globals.node,
            },
        },
        rules: {
            "@typescript-eslint/no-unused-vars": "warn",
            "@typescript-eslint/no-explicit-any": "warn",
            "prefer-const": "error",
            "no-var": "error",
            "no-duplicate-imports": [
                "error",
                {
                    allowSeparateTypeImports: true,
                },
            ],
            "no-console": "off",
            eqeqeq: ["error", "always"],
        },
    },
    prettierRecommended,
    {
        plugins: {
            "@stylistic": stylistic,
        },

        rules: {
            // 연속된 빈 줄은 최대 한 줄 허용
            "@stylistic/no-multiple-empty-lines": [
                "error",
                {
                    max: 1,
                    maxBOF: 0,
                    maxEOF: 0,
                },
            ],

            // 주석 앞에 빈 줄 자동 생성
            "@stylistic/lines-around-comment": [
                "error",
                {
                    beforeLineComment: true,
                    beforeBlockComment: true,
                    afterLineComment: false,
                    afterBlockComment: false,
                    allowBlockStart: true,
                    allowObjectStart: true,
                    allowArrayStart: true,
                },
            ],

            // 구문별 빈 줄 자동 생성
            "@stylistic/padding-line-between-statements": [
                "error",

                // import 선언부 구분
                { blankLine: "always", prev: "import", next: "*" },
                { blankLine: "any", prev: "import", next: "import" },

                // 변수 선언부 구분
                { blankLine: "always", prev: ["const", "let", "var"], next: "*" },
                { blankLine: "any", prev: ["const", "let", "var"], next: ["const", "let", "var"] },

                // 함수 선언부 구분
                { blankLine: "always", prev: "*", next: "function" },
                { blankLine: "always", prev: "function", next: "*" },

                // 클래스 선언부 구분
                { blankLine: "always", prev: "*", next: "class" },
                { blankLine: "always", prev: "class", next: "*" },

                // 조건문 구분
                { blankLine: "always", prev: "*", next: "if" },
                { blankLine: "always", prev: "if", next: "*" },

                // 반복문 구분
                { blankLine: "always", prev: "*", next: ["for", "while", "do"] },
                { blankLine: "always", prev: ["for", "while", "do"], next: "*" },

                // 예외 처리 구분
                { blankLine: "always", prev: "*", next: "try" },
                { blankLine: "always", prev: "try", next: "*" },

                // 여러 줄로 구성된 표현식 구분
                { blankLine: "always", prev: "multiline-expression", next: "*" },

                // return 구문 구분
                { blankLine: "always", prev: "*", next: "return" },

                // export 구문 구분
                { blankLine: "always", prev: "*", next: "export" },
            ],
        },
    },
];

export default eslintConfig;
