import type { Context } from "koa";
import { Controller, Get } from "../decorators/route.js";
import { FormulaToSvgService } from "../services/formulaToSvgService.js";
import { limitFormulaRender } from "../middleware/rateLimit.js";
import { badRequest, HttpError } from "../utils/http/httpError.js";

const MAX_FORMULA_LENGTH = 4096;

function readFormula(querystring: string): string {
  const formulaParameter = querystring
    .split("&")
    .find((parameter) => parameter.slice(0, parameter.indexOf("=")) === "formula");
  const encodedFormula = formulaParameter?.slice("formula=".length);

  if (encodedFormula === undefined || encodedFormula === "") {
    badRequest("formula is required");
  }

  let formula: string;
  try {
    // Decode the raw query string directly so a literal `+` remains a plus
    // operator instead of being interpreted as an HTML-form space.
    formula = decodeURIComponent(encodedFormula).trim();
  } catch {
    badRequest("formula contains invalid URL encoding");
  }

  if (!formula) {
    badRequest("formula is required");
  }

  if (Array.from(formula).length > MAX_FORMULA_LENGTH) {
    badRequest(`formula must not exceed ${MAX_FORMULA_LENGTH} characters`);
  }

  return formula;
}

@Controller("")
export class FormulaController {
  private readonly formulaToSvgService = new FormulaToSvgService();

  @Get("/formulaToSvg")
  async formulaToSvg(ctx: Context): Promise<void> {
    const formula = readFormula(ctx.querystring);

    try {
      const result = await this.formulaToSvgService.formulaToSvg(formula, () => limitFormulaRender(ctx));
      ctx.status = 200;
      ctx.type = "image/svg+xml";
      ctx.set("Cache-Control", "public, max-age=86400");
      ctx.set("X-Formula-Cache", result.cache);
      ctx.body = result.svg;
    } catch (error) {
      if (error instanceof HttpError) {
        if (!ctx.response.get("Retry-After")) ctx.set("Retry-After", "1");
        throw error;
      }
      const message = error instanceof Error ? error.message : "invalid formula";
      badRequest(`invalid formula: ${message}`);
    }
  }
}
