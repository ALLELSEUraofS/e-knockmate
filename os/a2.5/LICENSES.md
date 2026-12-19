# ライセンス台帳 ｜ A1
- NuraOS 830b20a61de65a6063ead2c33807218ab7fd165d の [rootfs/init](https://github.com/YASSERRMD/NuraOS/blob/830b20a61de65a6063ead2c33807218ab7fd165d/rootfs/init) を改変。MIT、Copyright (c) 2024 Mohamed Yasser。許諾文・免責全文は upstream/LICENSE。原文、差分、改変起動スクリプトと共に保持し、生成物にも /usr/share/licenses/NuraOS として配置。
- Linux 6.12.117 cloud amd64。カーネル全体は [GPL-2.0-only](https://docs.kernel.org/process/license-rules.html)。各ファイルの条件、UAPI例外、Debianの変更や署名関連も公開前に確認する。
- [BusyBox](https://busybox.net/license.html) 1.37.0 Debian static はGPLv2。パッケージのBuilt-Usingはglibc 2.41-12+deb13u4。静的リンク部分についてはLGPL等の条件、再リンク手段も別途確認する。
- このアーカイブにLinux・BusyBoxのバイナリは含まない。生成物を外部配布する際は対応する完全なソース、パッチ、ビルド手順、ライセンス表示などを対象バージョンごとに揃え、GPLv2第3条等への適合を確認する。入力URLとハッシュだけで配布義務を満たすとは扱わない。
- QEMU、Python、GNU cpio、gzip、curl、dpkgはホスト上の道具。配布物に含めていない。NuraOSの推論ランタイムや重みも未収録。今後追加するモデル、フォント、辞書、ゲームは個別に確認する。
- 新規作成部分の一般公開ライセンスは作者の決定待ち。上流のMIT許諾はそのまま維持。A1は手元での開発・試験用。
- A1T では guest/mate.c をホストの libc と静的リンク。生成バイナリの再配布時には当該 libc の条件も確認。ここにはソースのみ収録。

## A2
この版はA1Tから派生したソースキット。inputs.lockで固定したDebian版のLinux amd64（汎用）、BusyBox、glibc、Python 3.13 minimal、Expat、zlibを利用。Debianパッケージに含まれる /usr/share/doc/*/copyright を版ごとに参照。ホストのSYSLINUX、GRUB、gccとlibcの一部が生成物に含まれる。生成したバイナリやUSBイメージの再配布は未整備。配布前に対応ソース、変更内容、ビルド・再リンク方法、各ライセンス、著作権表示等を揃える。配布用モデルは含めていない。

## A2.5 — 2026-12-20

The author has selected GPL-3.0-or-later for the
original e-Knockmate code in this A2.5 source kit.

SPDX-License-Identifier: GPL-3.0-or-later

Third-party components retain their original licenses.
NuraOS-derived portions retain their MIT notices.

Linux, BusyBox, sudo, Python, libc and other dependencies
remain subject to their respective upstream licenses.

Independent AI modules and models are not automatically
covered by this licensing decision.

This is a source-only release candidate.
Binary redistribution compliance remains pending.

See LICENSE for the GNU GPL version 3 text.
