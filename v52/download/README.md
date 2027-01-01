# HUTOR Reborn V5.2 · Windows x64 и Linux x86_64

Загрузите все пять частей **одного** архива в одну папку. Общий объём — 239 402 255 байт.

[Скачать 001](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v5.2-progression/v52/download/HUTOR-V5.2.zip.001) · [002](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v5.2-progression/v52/download/HUTOR-V5.2.zip.002) · [003](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v5.2-progression/v52/download/HUTOR-V5.2.zip.003) · [004](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v5.2-progression/v52/download/HUTOR-V5.2.zip.004) · [005](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v5.2-progression/v52/download/HUTOR-V5.2.zip.005) · [SHA-256](SHA256SUMS)

**Windows.** В 7-Zip откройте HUTOR-V5.2.zip.001, распакуйте папку полностью и запустите HUTOR.exe. Для проверки сумм используйте `Get-FileHash -Algorithm SHA256 HUTOR-V5.2.zip.00*` в PowerShell.

**Linux.** Если скачали SHA256SUMS, выполните и первую строку.

```sh
sha256sum -c SHA256SUMS
cat HUTOR-V5.2.zip.00[1-5] > HUTOR-V5.2.zip
unzip HUTOR-V5.2.zip
cd HUTOR-V5.2
chmod +x HUTOR.x86_64
./HUTOR.x86_64
```

Файл HUTOR.pck нужен обеим версиям. Сборки без цифровой подписи. Версия Windows требует проверки на Windows. [Управление, каталог сохранений и импорт](../START.txt) · [Проверки и ограничения](../README.md).
