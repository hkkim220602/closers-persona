export default {
    extends: ["stylelint-config-standard-scss"],
    plugins: ["stylelint-order"],
    customSyntax: "postcss-scss",
    ignoreFiles: ["node_modules/**", "dist/**"],

    rules: {
        // CSS 속성 사이 빈 줄 제거
        "declaration-empty-line-before": "never",

        // 선택자 블록 사이 빈 줄 유지
        "rule-empty-line-before": [
            "always-multi-line",
            {
                except: ["first-nested"],
            },
        ],

        // @media, @include, @use 등의 기존 빈 줄 유지
        "at-rule-empty-line-before": null,

        // SCSS 변수 선언 사이 빈 줄 제거
        "scss/dollar-variable-empty-line-before": "never",

        // SCSS 중첩 선택자 허용
        "selector-class-pattern": null,
        "scss/selector-no-redundant-nesting-selector": null,

        // CSS 속성 순서 정렬
        "order/properties-order": [
            [
                // 위치
                "position",
                "top",
                "right",
                "bottom",
                "left",
                "z-index",

                // 레이아웃
                "display",
                "flex-direction",
                "flex-wrap",
                "flex",
                "flex-grow",
                "flex-shrink",
                "flex-basis",
                "justify-content",
                "align-items",
                "align-content",
                "align-self",
                "grid-template-columns",
                "grid-template-rows",
                "gap",
                "column-gap",
                "row-gap",

                // 크기
                "box-sizing",
                "width",
                "min-width",
                "max-width",
                "height",
                "min-height",
                "max-height",

                // 외부 및 내부 여백
                "margin",
                "margin-top",
                "margin-right",
                "margin-bottom",
                "margin-left",
                "padding",
                "padding-top",
                "padding-right",
                "padding-bottom",
                "padding-left",

                // 테두리
                "border",
                "border-width",
                "border-style",
                "border-color",
                "border-radius",
                "outline",

                // 배경
                "background",
                "background-color",
                "background-image",
                "background-position",
                "background-size",
                "background-repeat",

                // 글꼴 및 텍스트
                "font",
                "font-family",
                "font-size",
                "font-weight",
                "font-style",
                "line-height",
                "letter-spacing",
                "color",
                "text-align",
                "text-decoration",
                "text-transform",
                "text-overflow",
                "white-space",
                "word-break",
                "vertical-align",

                // 시각적 속성
                "overflow",
                "overflow-x",
                "overflow-y",
                "visibility",
                "opacity",
                "box-shadow",
                "text-shadow",
                "filter",

                // 사용자 인터랙션
                "cursor",
                "pointer-events",
                "user-select",

                // 변형 및 애니메이션
                "transform",
                "transform-origin",
                "transition",
                "transition-property",
                "transition-duration",
                "transition-timing-function",
                "transition-delay",
                "animation",
                "animation-name",
                "animation-duration",
                "animation-timing-function",
                "animation-delay",
                "animation-iteration-count",
                "animation-fill-mode",
            ],
            {
                unspecified: "bottomAlphabetical",
            },
        ],
    },
};
