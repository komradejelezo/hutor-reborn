# HUTOR Reborn V4.1 · Windows x64 и Linux x86_64

Загрузите все пять частей **одного** архива в одну папку. Общий объём — 239 375 569 байт.

[Скачать 001](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v4.1-stability/v41/download/HUTOR-V4.1.zip.001) · [002](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v4.1-stability/v41/download/HUTOR-V4.1.zip.002) · [003](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v4.1-stability/v41/download/HUTOR-V4.1.zip.003) · [004](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v4.1-stability/v41/download/HUTOR-V4.1.zip.004) · [005](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v4.1-stability/v41/download/HUTOR-V4.1.zip.005) · [SHA-256](SHA256SUMS)

**Windows.** В 7-Zip откройте HUTOR-V4.1.zip.001, распакуйте папку полностью и запустите HUTOR.exe. Для проверки сумм используйте `Get-FileHash -Algorithm SHA256 HUTOR-V4.1.zip.00*` в PowerShell.

**Linux.** Если скачали SHA256SUMS, выполните и первую строку.

```sh
sha256sum -c SHA256SUMS
cat HUTOR-V4.1.zip.00[1-5] > HUTOR-V4.1.zip
unzip HUTOR-V4.1.zip
cd HUTOR-V4.1
chmod +x HUTOR.x86_64
./HUTOR.x86_64
```

Файл HUTOR.pck нужен обеим версиям. Сборки без цифровой подписи. Версия Windows требует проверки на Windows. [Управление, каталог сохранений и импорт](../START.txt) · [Проверки и ограничения](../README.md).
