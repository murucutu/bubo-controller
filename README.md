# Bubo Controller — Historical archive

The official branch is master. This branch holds historical assets absent from the current runtime, not a deployable overlay.

| Origin | Recoverable revision | Historical value |
| --- | --- | --- |
| core | [b85995a](https://github.com/murucutu/bubo-controller/tree/b85995a022479b7a837e81b48696fa0d9748f8f5) | Embedded SVG drift checker (20 exclusive commits); [build.py](core/build.py) is a historical development utility. |
| dev | [d87ceb2](https://github.com/murucutu/bubo-controller/tree/d87ceb21aeaba096ce3173258eef711048410953) | Alternative prototype layouts and CSS (6 exclusive commits); [DualSense editable SVG](dev/dualsense.svg) is retained for future design studies, not an approved runtime layout. |
| experimental/silksong-qa | [9b2dc4d](https://github.com/murucutu/bubo-controller/tree/9b2dc4dd39d29d46e4f4ab6f8758e0f19106d58b) | Synthetic Xbox/arcade browser test (8 exclusive commits); [browser.cjs](experimental-silksong-qa/browser.cjs) retained as a test reference, requires historical checkout and Playwright. |
| experimental/av10 | [3f2312e](https://github.com/murucutu/bubo-controller/tree/3f2312e81ca433d93995fb0c7c76baa83d584525) | Streaming profile promoted to master; historical AV10 documentation recoverable at source SHA. |

No duplicated runtime, obsolete sprite sample, superseded documentation, generated QA images or workflows. Historical tools are not configured or validated for current master; recover complete original revisions via the linked commits. DCU 3.2 stage reference dcu32 is retained independently, even when identical to the official revision. No OBS or VisX file path changes.

Local reconciliation, 2026-12-31: `backup` and `local/master-20261226-171956-135` had the same tip [a2a27f7](https://github.com/murucutu/bubo-controller/tree/a2a27f78cc19ef970ae27023e04cf06dbd100fa6). Its already-published Git object is now retained by archive ancestry; no duplicate files or changes to the approved master runtime.
