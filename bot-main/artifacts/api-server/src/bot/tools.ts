/**
 * Safe utilities used by the bot.
 *
 * These are deliberately local, deterministic diagnostics. The old file
 * contained fake offensive operations (bomber, stealer, brute force, DDoS)
 * that produced invented results and made the product misleading.
 */
import crypto from "node:crypto";
import type { Context } from "telegraf";
import { escapeHtml } from "./visual.js";

export interface Tool {
  key: string;
  emoji: string;
  name: string;
  prompt: string;
  run: (ctx: Context, target: string, endMarkup?: any) => Promise<void>;
}

function result(ctx: Context, title: string, body: string, endMarkup?: any): Promise<any> {
  return ctx.reply(
    `${title}\n━━━━━━━━━━━━━━━━━━━━\n${body}`,
    { parse_mode: "HTML", ...(endMarkup ?? {}) }
  );
}

function asUrl(value: string): URL | null {
  try {
    const candidate = /^https?:\/\//i.test(value) ? value : `https://${value}`;
    const url = new URL(candidate);
    return url.hostname ? url : null;
  } catch {
    return null;
  }
}

const tools: Tool[] = [
  {
    key: "urlcheck",
    emoji: "🌐",
    name: "Анализ URL",
    prompt: "Отправь URL или домен для локального анализа:",
    run: async (ctx, target, endMarkup) => {
      const url = asUrl(target.trim());
      if (!url) {
        await result(ctx, "✗ <b>URL не распознан</b>", "Пример: <code>https://example.com/path</code>", endMarkup);
        return;
      }
      const params = [...url.searchParams.keys()];
      await result(
        ctx,
        "🌐 <b>АНАЛИЗ URL</b>",
        `Схема: <code>${escapeHtml(url.protocol.replace(":", ""))}</code>\n` +
        `Хост: <code>${escapeHtml(url.hostname)}</code>\n` +
        `Порт: <code>${escapeHtml(url.port || (url.protocol === "https:" ? "443" : "80"))}</code>\n` +
        `Путь: <code>${escapeHtml(url.pathname)}</code>\n` +
        `Параметров: <b>${params.length}</b>\n` +
        `HTTPS: <b>${url.protocol === "https:" ? "да" : "нет"}</b>`,
        endMarkup
      );
    },
  },
  {
    key: "emailcheck",
    emoji: "✉️",
    name: "Проверка Email",
    prompt: "Отправь email для проверки формата:",
    run: async (ctx, target, endMarkup) => {
      const email = target.trim().toLowerCase();
      const valid = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email);
      const domain = valid ? email.split("@")[1] : "";
      await result(
        ctx,
        "✉️ <b>ПРОВЕРКА EMAIL</b>",
        `Адрес: <code>${escapeHtml(email)}</code>\n` +
        `Формат: <b>${valid ? "корректный" : "некорректный"}</b>\n` +
        (valid ? `Домен: <code>${escapeHtml(domain)}</code>\n` : "") +
        `<i>Проверка не отправляет письма и не проверяет доступ к чужому ящику.</i>`,
        endMarkup
      );
    },
  },
  {
    key: "hash",
    emoji: "#️⃣",
    name: "SHA-256",
    prompt: "Отправь текст для локального SHA-256:",
    run: async (ctx, target, endMarkup) => {
      const hash = crypto.createHash("sha256").update(target, "utf8").digest("hex");
      await result(
        ctx,
        "#️⃣ <b>SHA-256</b>",
        `Вход: <code>${escapeHtml(target.slice(0, 120))}</code>\nХэш:\n<code>${hash}</code>`,
        endMarkup
      );
    },
  },
  {
    key: "password",
    emoji: "🔐",
    name: "Надёжность пароля",
    prompt: "Отправь тестовый пароль для локальной оценки (он не сохраняется):",
    run: async (ctx, target, endMarkup) => {
      let score = 0;
      if (target.length >= 12) score++;
      if (/[a-z]/.test(target) && /[A-Z]/.test(target)) score++;
      if (/\d/.test(target)) score++;
      if (/[^A-Za-z0-9]/.test(target)) score++;
      const labels = ["очень слабый", "слабый", "средний", "хороший", "сильный"];
      await result(
        ctx,
        "🔐 <b>НАДЁЖНОСТЬ ПАРОЛЯ</b>",
        `Длина: <b>${target.length}</b>\nОценка: <b>${labels[score]}</b>\n` +
        `<i>Пароль анализируется только в памяти и не отправляется наружу.</i>`,
        endMarkup
      );
    },
  },
  {
    key: "json",
    emoji: "🧩",
    name: "JSON Formatter",
    prompt: "Отправь JSON для проверки и форматирования:",
    run: async (ctx, target, endMarkup) => {
      try {
        const parsed = JSON.parse(target);
        const formatted = JSON.stringify(parsed, null, 2);
        await result(ctx, "🧩 <b>JSON КОРРЕКТЕН</b>", `<pre>${escapeHtml(formatted.slice(0, 3500))}</pre>`, endMarkup);
      } catch (error) {
        await result(ctx, "✗ <b>JSON ОШИБКА</b>", `<code>${escapeHtml(error instanceof Error ? error.message : "Неверный JSON")}</code>`, endMarkup);
      }
    },
  },
  {
    key: "base64",
    emoji: "🔤",
    name: "Base64",
    prompt: "Отправь текст для кодирования/декодирования Base64:",
    run: async (ctx, target, endMarkup) => {
      const encoded = Buffer.from(target, "utf8").toString("base64");
      await result(ctx, "🔤 <b>BASE64</b>", `Кодировано:\n<code>${encoded}</code>`, endMarkup);
    },
  },
  {
    key: "headers",
    emoji: "📋",
    name: "HTTP Headers",
    prompt: "Вставь HTTP-заголовки, по одному на строку:",
    run: async (ctx, target, endMarkup) => {
      const lines = target.split(/\r?\n/).filter(Boolean);
      const parsed = lines.filter((line) => /^[\w-]+\s*:/u.test(line));
      await result(
        ctx,
        "📋 <b>РАЗБОР ЗАГОЛОВКОВ</b>",
        `Строк: <b>${lines.length}</b>\nРаспознано: <b>${parsed.length}</b>\n\n` +
        `<pre>${escapeHtml(parsed.join("\n").slice(0, 2800) || "Заголовки не найдены")}</pre>`,
        endMarkup
      );
    },
  },
  {
    key: "regex",
    emoji: "🔎",
    name: "Regex Tester",
    prompt: "Формат: /регулярное_выражение/ текст:",
    run: async (ctx, target, endMarkup) => {
      const match = target.match(/^\/(.+)\/\s+([\s\S]+)$/);
      if (!match) {
        await result(ctx, "🔎 <b>REGEX TESTER</b>", "Пример: <code>/cat/ concatenate</code>", endMarkup);
        return;
      }
      try {
        const re = new RegExp(match[1]!);
        const found = match[2]!.match(re);
        await result(ctx, "🔎 <b>REGEX TESTER</b>", `Совпадение: <b>${found ? "да" : "нет"}</b>\n` +
          (found ? `Результат: <code>${escapeHtml(found[0])}</code>` : ""), endMarkup);
      } catch (error) {
        await result(ctx, "✗ <b>ОШИБКА REGEX</b>", `<code>${escapeHtml(error instanceof Error ? error.message : "Неверное выражение")}</code>`, endMarkup);
      }
    },
  },
];

export const TOOLS = tools;
export const TOOLS_MAP: Record<string, Tool> = Object.fromEntries(tools.map((tool) => [tool.key, tool]));