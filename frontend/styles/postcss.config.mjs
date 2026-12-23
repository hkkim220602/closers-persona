// CSS 파일 Import 통합
import postcssImport from "postcss-import";

// SCSS 형태의 문법 파싱
import postcssScss from "postcss-scss";

// SCSS 방식의 중첩 선택자 지원
import postcssNested from "postcss-nested";

// 최신 CSS 문법 및 브라우저 호환성
import postcssPresetEnv from "postcss-preset-env";

// 브라우저 벤더 프리픽스 처리
import autoprefixer from "autoprefixer";

// 배포용 CSS 압축
import cssnano from "cssnano";

/**
 * SHOMNU AI PostCSS Configuration
 *
 * Development
 * - 원본 PostCSS 파일 추적
 * - 클래스 선택자 위치 추적
 * - Source Map 지원
 *
 * Production
 * - CSS 압축
 * - 주석 제거
 * - Source Map 제거
 */
export default (ctx = {}) => {
    // 배포 환경 확인
    const isProduction = ctx.env === "production" || process.env.NODE_ENV === "production";

    return {
        // SCSS 형태의 문법 파싱
        parser: postcssScss,

        // 개발 환경 Source Map 설정
        map: isProduction
            ? false
            : {
                  inline: true,
                  annotation: true,
                  sourcesContent: true,
              },

        // PostCSS 플러그인
        plugins: [
            // 외부 PostCSS 파일 통합
            postcssImport(),

            // BEM 중첩 선택자 컴파일
            postcssNested(),

            // 최신 CSS 문법 지원
            postcssPresetEnv({
                stage: 2,

                features: {
                    "nesting-rules": false,
                },

                autoprefixer: false,
            }),

            // 브라우저 호환성 처리
            autoprefixer(),

            // 배포 환경 CSS 압축
            ...(isProduction
                ? [
                      cssnano({
                          options: {
                              discardComments: {
                                  removeAll: true,
                              },
                          },
                      }),
                  ]
                : []),
        ],
    };
};
