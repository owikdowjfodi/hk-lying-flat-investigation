"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { resolve } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const root = resolve(__dirname, "..");
const data = JSON.parse(readFileSync(resolve(root, "data/master_data.json"), "utf8"));
const browser = { window: {} };
runInNewContext(readFileSync(resolve(root, "web/quiz_engine.js"), "utf8"), browser);
const engine = browser.window.HKLyingFlatEngine;
const base = {
  monthlyIncomeHKD: 15800,
  age: 22,
  weeklyHours: 40,
  monthlyRentHKD: 5000,
  currentSavingsHKD: 40000,
};
const calculate = (fields = {}) => engine.calculateHousing({ ...base, ...fields });
const answersFor = (profileIds) => Array.from(engine.questions, (question, index) =>
  question.options.find((option) => option.profileId === profileIds[index]).id);

test("Loads as a browser global and matches canonical calculator benchmarks and source links", () => {
  const { benchmarks, sources } = engine;
  const prh = data.prh_and_sdu_metrics.prh_income_asset_limits_1p.at(-1);
  const sdu = data.prh_and_sdu_metrics.subdivided_units;
  const housing = data.housing_affordability_series.at(-1);
  const earnings = data.wages_and_labour_series.median_monthly_earnings_excl_fdh_hkd.at(-1);
  const hours = data.wages_and_labour_series.working_hours;
  const livingCost = data.wages_and_labour_series.income_cliff_comparison_2025_2026[2];
  assert.equal(benchmarks.prh.financialYear, prh.financial_year);
  assert.equal(benchmarks.prh.incomeLimitHKD, prh.monthly_income_limit_hkd);
  assert.equal(benchmarks.prh.assetLimitHKD, prh.net_asset_limit_hkd);
  assert.equal(benchmarks.housing.demographiaYear, housing.year);
  assert.equal(benchmarks.housing.medianMultiple, housing.demographia_multiple);
  assert.equal(benchmarks.housing.overallMedianAreaSqM, sdu.overall_hk_median_floor_area_sqm);
  assert.equal(benchmarks.housing.onePersonSDURentShare, sdu.rent_to_income_ratio_1p_sdu_pct / 100);
  assert.equal(benchmarks.housing.allSDURentShare, sdu.rent_to_income_ratio_all_sdu_pct / 100);
  assert.equal(benchmarks.earnings.year, earnings.year);
  assert.equal(benchmarks.earnings.ages15to24HKD, earnings.age_15_24);
  assert.equal(benchmarks.earnings.ages25to34HKD, earnings.age_25_34);
  assert.equal(benchmarks.earnings.overallHKD, earnings.overall_15_plus);
  assert.equal(benchmarks.livingCosts.monthlyHKD, livingCost.monthly_hkd);
  assert.equal(benchmarks.hours.csdMedianExcludingFDH, hours.csd_2025_median_excl_fdh_hrs);
  assert.equal(benchmarks.hours.kisiShareAbove48, hours.kisi_over_48hrs_pct / 100);
  for (const id of ["S03", "S06", "S07", "S12"]) {
    const study = data.youth_surveys_compendium.find((item) => item.id === id);
    assert.equal(sources[id].url, study.url);
    assert.equal(sources[id].sampleN, study.sample_n);
    assert.ok(sources[id].finding.includes(study.key_metric_pct.toFixed(1) + "%"));
  }
  assert.equal(sources.A04.url, data.academic_citations.find((item) => item.id === "A04").doi_or_url);
});

test("Income below the cap passes the income screen", () => {
  const { prh } = calculate({ monthlyIncomeHKD: 12000 });
  assert.equal(prh.incomeMinusLimitHKD, -1230);
  assert.equal(prh.savingsMinusNetAssetLimitHKD, -255000);
  assert.equal(prh.passesEnteredAmountsScreen, true);
  assert.equal(prh.reverseMeritocracyDeadZone, false);
});

test("Equality passes both PRH thresholds and one cent above fails", () => {
  const atCap = calculate({ monthlyIncomeHKD: 13230, currentSavingsHKD: 295000 }).prh;
  assert.equal(atCap.passesEnteredAmountsScreen, true);
  assert.equal(atCap.reverseMeritocracyDeadZone, false);
  const aboveCap = calculate({ monthlyIncomeHKD: 13230.01, currentSavingsHKD: 295000.01 }).prh;
  assert.equal(aboveCap.incomeMinusLimitHKD, 0.01);
  assert.equal(aboveCap.savingsMinusNetAssetLimitHKD, 0.01);
  assert.equal(aboveCap.passesEnteredAmountsScreen, false);
  assert.equal(aboveCap.reverseMeritocracyDeadZone, true);
  const aboveAssetsOnly = calculate({ monthlyIncomeHKD: 13230, currentSavingsHKD: 295000.01 }).prh;
  assert.equal(aboveAssetsOnly.withinIncomeLimit, true);
  assert.equal(aboveAssetsOnly.passesEnteredAmountsScreen, false);
});

test("Youth median earnings land in the dead zone with no room under the benchmark budget", () => {
  const { prh, budget, ownership } = calculate();
  assert.equal(prh.incomeMinusLimitHKD, 2570);
  assert.equal(prh.reverseMeritocracyDeadZone, true);
  assert.equal(budget.incomeMinusLivingCostBenchmarkHKD, -989);
  assert.equal(budget.incomeMinusAgeGroupMedianHKD, 0);
  assert.equal(ownership.yearsToDownPayment, null);
  assert.equal(ownership.status, "no-saving-capacity");
});

test("Upper dead-zone boundary is inclusive and a high earner leaves the band", () => {
  assert.equal(calculate({ monthlyIncomeHKD: 35000 }).prh.reverseMeritocracyDeadZone, true);
  assert.equal(calculate({ monthlyIncomeHKD: 35000.01 }).prh.reverseMeritocracyDeadZone, false);
  const { prh, ownership, budget } = calculate({ monthlyIncomeHKD: 50000, age: 35 });
  assert.equal(prh.passesEnteredAmountsScreen, false);
  assert.equal(prh.reverseMeritocracyDeadZone, false);
  assert.equal(ownership.priceProxyHKD, 3756240);
  assert.equal(ownership.downPaymentHKD, 375624);
  assert.equal(ownership.monthlySavingHKD, 5000);
  assert.equal(ownership.yearsToDownPayment, (375624 - 40000) / (5000 * 12));
  assert.equal(budget.ageGroupMedianEarningsHKD, null);
  assert.equal(budget.ageWithinLivingCostStudyRange, false);
});

test("Zero income yields an undefined burden and saving horizon", () => {
  const { rent, ownership, prh } = calculate({ monthlyIncomeHKD: 0 });
  assert.equal(rent.rentToIncomeRatio, null);
  assert.equal(rent.gapVsOnePersonSDUPercentagePoints, null);
  assert.equal(rent.gapVsAllSDUPercentagePoints, null);
  assert.equal(ownership.yearsToDownPayment, null);
  assert.equal(prh.incomeMinusLimitHKD, -13230);
});

test("Rent-to-income comparisons use fractions and percentage-point gaps", () => {
  const { rent } = calculate({ monthlyIncomeHKD: 20000, monthlyRentHKD: 7580 });
  assert.equal(rent.rentToIncomeRatio, 0.379);
  assert.equal(rent.gapVsOnePersonSDUPercentagePoints, 0);
  assert.ok(Math.abs(rent.gapVsAllSDUPercentagePoints - 5.9) < 1e-12);
  assert.equal(calculate({ monthlyRentHKD: 0 }).rent.rentToIncomeRatio, 0);
  assert.equal(calculate({ monthlyRentHKD: 20000 }).rent.rentToIncomeRatio, 20000 / 15800);
});

test("High rent limits monthly savings without adding rent twice to benchmark costs", () => {
  const { budget, ownership } = calculate({ monthlyIncomeHKD: 20000, monthlyRentHKD: 19500, age: 29 });
  assert.equal(budget.expenseFloorHKD, 19500);
  assert.equal(budget.ageWithinLivingCostStudyRange, true);
  assert.equal(budget.ageGroupMedianEarningsHKD, 24500);
  assert.equal(ownership.monthlySavingHKD, 500);
  assert.equal(calculate({ monthlyIncomeHKD: 17000 }).ownership.monthlySavingHKD, 211);
  assert.equal(calculate({ monthlyIncomeHKD: 16789 }).ownership.monthlySavingHKD, 0);
});

test("Existing savings at or above the deposit give a zero horizon even with no income", () => {
  for (const currentSavingsHKD of [375624, 400000]) {
    const { ownership } = calculate({ monthlyIncomeHKD: 0, currentSavingsHKD });
    assert.equal(ownership.yearsToDownPayment, 0);
    assert.equal(ownership.shortfallHKD, 0);
    assert.equal(ownership.status, "target-met");
  }
});

test("Hours treat 48 as the boundary and handle the physical maximum", () => {
  const exact = calculate({ weeklyHours: 48 }).hours;
  assert.equal(exact.hoursAboveCSDMedian, 8);
  assert.equal(exact.hoursAboveExcessiveThreshold, 0);
  assert.equal(exact.exceedsExcessiveHoursThreshold, false);
  const extreme = calculate({ weeklyHours: 168 }).hours;
  assert.equal(extreme.hoursAboveCSDMedian, 128);
  assert.equal(extreme.hoursAboveExcessiveThreshold, 120);
  assert.equal(extreme.exceedsExcessiveHoursThreshold, true);
  assert.equal(extreme.hkFullTimeShareAbove48, 0.299);
  assert.equal(calculate({ weeklyHours: 48.01 }).hours.exceedsExcessiveHoursThreshold, true);
});

test("Calculator rejects out-of-range and malformed measurements", () => {
  for (const fields of [
    { weeklyHours: 169 }, { weeklyHours: -1 }, { weeklyHours: NaN }, { age: 20.2 },
    { monthlyIncomeHKD: "15800" }, { monthlyRentHKD: -1 }, { monthlyRentHKD: 1.001 },
    { currentSavingsHKD: Infinity }, { age: -1 },
  ]) {
    assert.throws(() => calculate(fields), { name: "RangeError" });
  }
});

for (const profileId of Object.keys(engine.profiles)) {
  test("Diagnostic can return " + profileId + " with traceable citations", () => {
    const result = engine.scoreDiagnostic(answersFor(Array(6).fill(profileId)));
    assert.equal(result.profileId, profileId);
    assert.equal(result.scores[profileId], 6);
    assert.equal(result.isTied, false);
    assert.ok(result.profile.sourceIds.every((id) => Object.hasOwn(engine.sources, id)));
  });
}

test("Diagnostic reports all tied leaders and uses the last leader-aligned answer", () => {
  const choices = ["minimalist", "striver", "minimalist", "striver", "traditional", "adapter"];
  const result = engine.scoreDiagnostic(answersFor(choices));
  assert.equal(result.profileId, "striver");
  assert.equal(result.isTied, true);
  assert.deepEqual(Array.from(result.leadingProfileIds), ["minimalist", "striver"]);
});

test("Diagnostic rejects incomplete and invalid answers", () => {
  assert.throws(() => engine.scoreDiagnostic(["keep-eligibility"]), { name: "TypeError" });
  assert.throws(() => engine.scoreDiagnostic(Array(6).fill("bad-id")), { name: "RangeError" });
  assert.throws(() => engine.scoreDiagnostic(Array(6)), { name: "RangeError" });
});

test("Existing exhibition site can render the calculator and question-keyed diagnostic", () => {
  const res = engine.calculateHousingCliff(base);
  assert.equal(res.headlineStatus, "Reverse Meritocracy Dead Zone");
  assert.match(res.summary, /illustrative band/);
  assert.equal(res.prhEligibility.incomeDeltaHKD, 2570);
  assert.equal(res.prhEligibility.eligibleOverall, false);
  assert.equal(res.prhEligibility.inReverseMeritocracyDeadZone, true);
  assert.equal(res.rentBurden.rentToIncomePct, (5000 / 15800) * 100);
  assert.match(res.rentBurden.benchmarkComparison, /one-person SDU.*all-SDU/);
  assert.equal(res.homeownership.yearsToDownPayment, null);
  assert.equal(res.livingCostGap.statusLabel, "below benchmark");
  assert.equal(res.overwork.classification, "At the local median");

  const diagnosticQuestions = engine.getDiagnosticQuestions();
  const answerIds = answersFor(Array(6).fill("minimalist"));
  const answers = Object.fromEntries(Array.from(diagnosticQuestions, (question, i) => [question.id, answerIds[i]]));
  const diagnostic = engine.scoreDiagnostic(answers);
  assert.equal(diagnostic.primaryProfile.title, "Strategic Minimalist / Quiet Opt-Out");
  assert.match(diagnostic.primaryProfile.empiricalAnchor, /30\.5%.*45\.0%/);
  assert.match(diagnostic.primaryProfile.citations.join(" "), /S03.*S12/);
});
