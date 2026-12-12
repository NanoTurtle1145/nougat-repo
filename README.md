# Nougat APT repo

Sileo / Zebra / Cydia 源：`https://nanoturtle1145.github.io/nougat-repo/`

托管内容：Nougat（Android 通知抽屉）iOS 15 移植版，rootful（`iphoneos-arm`）与 rootless（`iphoneos-arm64`）两个包。

## 更新流程

1. 把新 `.deb` 放进 `debs/`
2. 运行 `python3 make_repo.py`（重新生成 `Packages` / `Packages.gz` / `Release`）
3. 提交并推送 `gh-pages` 分支

GitHub Pages 会直接以仓库根目录提供这些文件。
