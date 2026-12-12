(function (window) {
  "use strict";

  function freeze(value) {
    if (value && typeof value === "object") {
      Object.values(value).forEach(freeze);
      Object.freeze(value);
    }
    return value;
  }

  // Source snapshot from data/master_data.json. The Node tests check values against the JSON.
  const benchmarks = freeze({
    prh: { financialYear: "2026/27", incomeLimitHKD: 13230, assetLimitHKD: 295000 },
    housing: {
      demographiaYear: 2025,
      medianMultiple: 14.1,
      overallMedianAreaSqM: 40.0,
      onePersonSDURentShare: 0.379,
      allSDURentShare: 0.32,
    },
    earnings: { year: 2025, ages15to24HKD: 15800, ages25to34HKD: 24500, overallHKD: 22200 },
    livingCosts: { year: 2023, monthlyHKD: 16789, minimumAge: 18, maximumAge: 29 },
    hours: { year: 2025, csdMedianExcludingFDH: 40, kisiShareAbove48: 0.299 },
  });

  // Scenario settings supplied by the brief or chosen for the budget illustration.
  const scenario = freeze({
    deadZoneUpperIncomeHKD: 35000,
    downPaymentShare: 0.10,
    savingRateCeiling: 0.10,
    excessiveWeeklyHoursThreshold: 48,
    scope: {
      prh: "The screen compares income and entered savings with the published limits. Savings represent only part of net assets. Housing Authority rules determine full eligibility.",
      ownership: "The HK$35,000 cutoff defines the illustration. Mortgage approval depends on lender and borrower information.",
      price: "The price proxy applies Demographia's market-wide multiple to annualized median individual earnings. The 40 m² figure represents Hong Kong's overall median dwelling area. The dataset supplies no observed median price for private flats of that size.",
      budget: "The budget uses the larger of entered rent and the Lingnan living-cost benchmark and caps deposit saving at 10% of income. The projection holds prices, income and costs fixed and excludes interest, fees and taxes.",
      hours: "The ILO comparison uses more than 48 weekly hours. The 29.9% figure comes from Kisi's Hong Kong full-time worker benchmark.",
    },
  });

  const sources = freeze({
    HKHA: { label: "Hong Kong Housing Authority, one-person PRH limits for 2026/27" },
    DEMOGRAPHIA: { label: "Demographia International Housing Affordability, 2026 edition (2025 market data)" },
    SDU: { label: "Hong Kong Census and Statistics Department and Housing Bureau SDU benchmarks" },
    CSD_EARNINGS: { label: "Census and Statistics Department, Table 210-06314A (2025)" },
    CSD_HOURS: { label: "Census and Statistics Department, Table 210-06312 (2025)" },
    KISI: { label: "Kisi Work–Life Balance Index, Hong Kong" },
    ILO: { label: "International Labour Organization, excessive working hours benchmark" },
    S03: {
      label: "Federation of Public Housing Estates & Youth Coalitions, Hong Kong Youth Housing Expectations 2024 Survey",
      url: "https://www.hkph.org",
      sampleN: 367,
      finding: "30.5% would consider lying flat for PRH and 59.1% would not cut pay for PRH.",
    },
    S06: {
      label: "Lingnan University & Oxfam Hong Kong, Employment Predicament of the Poor New Generation (2023)",
      url: "https://commons.ln.edu.hk/ccrd_report/4",
      sampleN: 417,
      finding: "40.0% identified as poor. Average personal living costs were HK$16,789 per month.",
    },
    S07: {
      label: "HKFYG Youth Research Centre, Youth Value Indicators 2025 (published October 2026)",
      url: "https://www.hkfyg.org.hk",
      sampleN: 528,
      finding: "59.7% were pessimistic about upward mobility, 80.3% felt useful and 83.5% valued lifelong learning.",
    },
    S12: {
      label: "Randstad Hong Kong, 2025 Workmonitor Local Report",
      url: "https://www.randstad.com.hk",
      sampleN: 750,
      finding: "45.0% of surveyed Millennials reported having quiet quit. The sample size is for the full workforce survey.",
    },
    A04: {
      label: "Ma, Chan & van Ameijde, Cross-Border Living in Hong Kong and Shenzhen (2025)",
      url: "https://www.doi.org/10.55412/12.03",
      finding: "The study examines residential preferences among young professionals in Hong Kong and Shenzhen.",
    },
  });

  const profiles = freeze({
    minimalist: {
      label: "Strategic Minimalist / Quiet Opt-Out",
      description: "You prioritize predictable costs and clear limits on the time and income you trade for work.",
      sourceIds: ["S03", "S12"],
    },
    striver: {
      label: "Pragmatic Striver Under Strain",
      description: "You want to keep progressing while managing the strain of housing costs, work demands and uncertain returns.",
      sourceIds: ["S06", "S07", "S12"],
    },
    adapter: {
      label: "Border-Arbitrage & Slasher Adapter",
      description: "You are open to combining jobs or working across locations to gain flexibility and stretch your budget.",
      sourceIds: ["A04", "S06"],
    },
    traditional: {
      label: "Traditional Mobility Pursuer",
      description: "You favor a stable career ladder and continued investment in skills, earnings and longer-term goals.",
      sourceIds: ["S03", "S07"],
    },
  });

  function option(id, label, profileId) {
    return { id, label, profileId };
  }

  const questions = freeze([
    {
      id: "pay-rise",
      prompt: "A pay rise would push you over the one-person PRH income limit. How would you respond?",
      sourceIds: ["S03"],
      options: [
        option("keep-eligibility", "Keep my pay within the PRH limit if I can afford to.", "minimalist"),
        option("compare-budgets", "Compare both budgets and accept only if the numbers work.", "striver"),
        option("explore-locations", "Explore work or housing in different locations before deciding.", "adapter"),
        option("take-progression", "Take the pay rise to build my long-term earnings.", "traditional"),
      ],
    },
    {
      id: "workload",
      prompt: "Your employer regularly asks for extra work outside your agreed hours. What would you do?",
      sourceIds: ["S12"],
      options: [
        option("negotiate-workload", "Ask which tasks can wait and negotiate a manageable workload.", "striver"),
        option("seek-flexibility", "Look for work arrangements with more control over my time.", "adapter"),
        option("tie-to-advancement", "Take on extra work if it offers a clear route to advancement.", "traditional"),
        option("stick-to-hours", "Keep to the hours and duties I agreed to.", "minimalist"),
      ],
    },
    {
      id: "rising-costs",
      prompt: "If rent and living costs reduced your savings, what would you try first?",
      sourceIds: ["S06", "A04"],
      options: [
        option("combine-income", "Compare costs across locations or try a second source of income.", "adapter"),
        option("raise-salary", "Pursue a higher-paid position in my field.", "traditional"),
        option("lower-costs", "Reduce fixed costs and protect a simpler routine.", "minimalist"),
        option("balance-budget", "Adjust my budget and work toward a pay increase I can sustain.", "striver"),
      ],
    },
    {
      id: "learning",
      prompt: "How would you use time set aside for learning?",
      sourceIds: ["S07"],
      options: [
        option("earn-credential", "Build a credential or skill that advances my main career.", "traditional"),
        option("learn-for-interest", "Study something I enjoy without needing it to advance my career.", "minimalist"),
        option("learn-in-stages", "Build a useful skill in stages around my workload.", "striver"),
        option("build-portable-skills", "Learn skills I can use across clients, jobs or locations.", "adapter"),
      ],
    },
    {
      id: "housing-plan",
      prompt: "Which housing plan is closest to what you would choose today?",
      sourceIds: ["S03", "S06", "A04"],
      options: [
        option("keep-options-open", "Keep saving but adjust my target as costs and earnings change.", "striver"),
        option("prefer-stability", "Prioritize an affordable tenancy and predictable housing costs.", "minimalist"),
        option("plan-for-ownership", "Work toward local homeownership through a steady savings plan.", "traditional"),
        option("compare-areas", "Keep several locations open, including places across the border.", "adapter"),
      ],
    },
    {
      id: "priority",
      prompt: "When these goals compete, which would you prioritize?",
      sourceIds: ["S03", "S06", "S07", "S12", "A04"],
      options: [
        option("prioritize-flexibility", "Flexibility to move between projects or places.", "adapter"),
        option("prioritize-time", "Time outside work and lower fixed costs.", "minimalist"),
        option("prioritize-advancement", "A clear path to career advancement.", "traditional"),
        option("prioritize-progress", "Steady progress at a pace my budget and time can support.", "striver"),
      ],
    },
  ]);

  function toCents(value, name) {
    const cents = Number.isFinite(value) ? Math.round(value * 100) : NaN;
    if (!Number.isSafeInteger(cents) || value < 0 || cents / 100 !== value) {
      throw new RangeError(name + " must be a non-negative number in HKD with at most two decimal places.");
    }
    return cents;
  }

  function calculateHousing(inputs) {
    const { monthlyIncomeHKD, age, weeklyHours, monthlyRentHKD, currentSavingsHKD } = inputs;
    const income = toCents(monthlyIncomeHKD, "monthlyIncomeHKD");
    const rent = toCents(monthlyRentHKD, "monthlyRentHKD");
    const savings = toCents(currentSavingsHKD, "currentSavingsHKD");

    if (!Number.isSafeInteger(age) || age < 0) {
      throw new RangeError("age must be a non-negative whole number.");
    }
    if (!Number.isFinite(weeklyHours) || weeklyHours < 0 || weeklyHours > 7 * 24) {
      throw new RangeError("weeklyHours must be between zero and 168.");
    }

    const { prh, housing, earnings, livingCosts, hours } = benchmarks;
    const incomeDelta = income - prh.incomeLimitHKD * 100;
    const savingsDelta = savings - prh.assetLimitHKD * 100;
    const rentShare = income === 0 ? null : rent / income;
    const livingCostDelta = income - livingCosts.monthlyHKD * 100;
    const priceProxyHKD = Math.round(housing.medianMultiple * earnings.overallHKD * 12 * 100) / 100;
    const downPayment = Math.round(priceProxyHKD * scenario.downPaymentShare * 100);
    const shortfall = Math.max(0, downPayment - savings);
    const expenseFloor = Math.max(rent, livingCosts.monthlyHKD * 100);
    const monthlySaving = Math.max(0, Math.min(Math.floor(income * scenario.savingRateCeiling), income - expenseFloor));
    const years = shortfall === 0 ? 0 : monthlySaving === 0 ? null : shortfall / (monthlySaving * 12);
    const wageBenchmark = age >= 15 && age <= 24 ? earnings.ages15to24HKD
      : age >= 25 && age <= 34 ? earnings.ages25to34HKD : null;

    return {
      prh: {
        incomeLimitHKD: prh.incomeLimitHKD,
        netAssetLimitHKD: prh.assetLimitHKD,
        incomeMinusLimitHKD: incomeDelta / 100,
        savingsMinusNetAssetLimitHKD: savingsDelta / 100,
        withinIncomeLimit: incomeDelta <= 0,
        savingsWithinNetAssetLimit: savingsDelta <= 0,
        passesEnteredAmountsScreen: incomeDelta <= 0 && savingsDelta <= 0,
        reverseMeritocracyDeadZone: incomeDelta > 0 && income <= scenario.deadZoneUpperIncomeHKD * 100,
        sourceIds: ["HKHA"],
      },
      rent: {
        rentToIncomeRatio: rentShare,
        onePersonSDUMedianRatio: housing.onePersonSDURentShare,
        allSDUMedianRatio: housing.allSDURentShare,
        gapVsOnePersonSDUPercentagePoints: rentShare === null ? null : (rentShare - housing.onePersonSDURentShare) * 100,
        gapVsAllSDUPercentagePoints: rentShare === null ? null : (rentShare - housing.allSDURentShare) * 100,
        sourceIds: ["SDU"],
      },
      ownership: {
        referenceAreaSqM: housing.overallMedianAreaSqM,
        priceProxyHKD,
        downPaymentHKD: downPayment / 100,
        shortfallHKD: shortfall / 100,
        monthlySavingHKD: monthlySaving / 100,
        yearsToDownPayment: years,
        status: shortfall === 0 ? "target-met" : years === null ? "no-saving-capacity" : "saving",
        sourceIds: ["DEMOGRAPHIA", "CSD_EARNINGS", "SDU", "S06"],
      },
      budget: {
        monthlyLivingCostBenchmarkHKD: livingCosts.monthlyHKD,
        incomeMinusLivingCostBenchmarkHKD: livingCostDelta / 100,
        ageWithinLivingCostStudyRange: age >= livingCosts.minimumAge && age <= livingCosts.maximumAge,
        expenseFloorHKD: expenseFloor / 100,
        ageGroupMedianEarningsHKD: wageBenchmark,
        incomeMinusAgeGroupMedianHKD: wageBenchmark === null ? null : (income - wageBenchmark * 100) / 100,
        sourceIds: ["S06", "CSD_EARNINGS"],
      },
      hours: {
        csdMedianExcludingFDH: hours.csdMedianExcludingFDH,
        hoursAboveCSDMedian: weeklyHours - hours.csdMedianExcludingFDH,
        excessiveWeeklyHoursThreshold: scenario.excessiveWeeklyHoursThreshold,
        hoursAboveExcessiveThreshold: weeklyHours - scenario.excessiveWeeklyHoursThreshold,
        exceedsExcessiveHoursThreshold: weeklyHours > scenario.excessiveWeeklyHoursThreshold,
        hkFullTimeShareAbove48: hours.kisiShareAbove48,
        sourceIds: ["CSD_HOURS", "ILO", "KISI"],
      },
    };
  }

  // Present the same calculation through the exhibition site's existing interface.
  function calculateHousingCliff(inputs) {
    const { prh, rent, ownership, budget, hours } = calculateHousing(inputs);
    const deadZone = prh.reverseMeritocracyDeadZone;
    const meetsScreen = prh.passesEnteredAmountsScreen;
    const headlineStatus = deadZone ? "Reverse Meritocracy Dead Zone"
      : meetsScreen ? "Within the entered PRH limits" : "Above an entered PRH limit";
    const thresholdNote = deadZone
      ? "Your income exceeds the one-person PRH cap and falls within the illustrative band up to HK$35,000."
      : "The screen compares your income and savings with the published one-person PRH limits.";
    const rentComparison = (gap, group) => gap === 0 ? "matches the " + group + " median"
      : "is " + Math.abs(gap).toFixed(1) + " percentage points " + (gap > 0 ? "above" : "below") + " the " + group + " median";

    return {
      headlineStatus,
      summary: thresholdNote + " " + (deadZone ? scenario.scope.ownership
        : "The Housing Authority assesses eligibility using its full rules, including all net assets.")
        + " The deposit estimate uses a price proxy and a 10% monthly saving ceiling.",
      prhEligibility: {
        ...prh,
        incomeDeltaHKD: prh.incomeMinusLimitHKD,
        incomeEligible: prh.withinIncomeLimit,
        assetEligible: prh.savingsWithinNetAssetLimit,
        eligibleOverall: meetsScreen,
        inReverseMeritocracyDeadZone: deadZone,
      },
      rentBurden: {
        ...rent,
        rentToIncomePct: rent.rentToIncomeRatio === null ? null : rent.rentToIncomeRatio * 100,
        benchmarkComparison: rent.rentToIncomeRatio === null ? "A positive income is needed for this comparison."
          : "Your rent burden " + rentComparison(rent.gapVsOnePersonSDUPercentagePoints, "one-person SDU")
            + " and " + rentComparison(rent.gapVsAllSDUPercentagePoints, "all-SDU") + ".",
      },
      homeownership: ownership,
      livingCostGap: {
        ...budget,
        statusLabel: budget.incomeMinusLivingCostBenchmarkHKD === 0 ? "at benchmark"
          : budget.incomeMinusLivingCostBenchmarkHKD > 0 ? "above benchmark" : "below benchmark",
      },
      overwork: {
        ...hours,
        classification: hours.exceedsExcessiveHoursThreshold ? "Above 48 hours"
          : hours.hoursAboveCSDMedian === 0 ? "At the local median"
            : hours.hoursAboveCSDMedian > 0 ? "Above the local median" : "Below the local median",
      },
    };
  }

  function scoreDiagnostic(answers) {
    const answerIds = answers && typeof answers === "object" && !Array.isArray(answers)
      ? questions.map((question) => Object.hasOwn(answers, question.id) ? answers[question.id] : undefined)
      : answers;
    if (!Array.isArray(answerIds) || answerIds.length !== questions.length) {
      throw new TypeError("Supply one answer ID per question in question order.");
    }
    const scores = { minimalist: 0, striver: 0, adapter: 0, traditional: 0 };
    const chosen = questions.map((question, index) => {
      const answer = question.options.find((item) => item.id === answerIds[index]);
      if (!answer) {
        throw new RangeError("Invalid answer for " + question.id + ".");
      }
      scores[answer.profileId] += 1;
      return answer.profileId;
    });
    const highestScore = Math.max(...Object.values(scores));
    const leadingProfileIds = Object.keys(scores).filter((id) => scores[id] === highestScore);
    const profileId = chosen.reverse().find((id) => leadingProfileIds.includes(id));
    const profile = profiles[profileId];

    return {
      profileId,
      profile,
      scores,
      leadingProfileIds,
      isTied: leadingProfileIds.length > 1,
      primaryProfile: {
        title: profile.label,
        summary: profile.description,
        empiricalAnchor: profile.sourceIds.map((id) => sources[id].finding).join(" "),
        citations: profile.sourceIds.map((id) => id + " " + sources[id].label),
      },
    };
  }

  window.HKLyingFlatEngine = freeze({
    benchmarks,
    scenario,
    sources,
    profiles,
    questions,
    diagnosticScope: "These editorial profiles summarize the choices you marked. The survey findings provide context for the questions. The profiles and scores have no population estimates or clinical interpretation.",
    calculateHousing,
    calculateHousingCliff,
    getDiagnosticQuestions: () => questions,
    scoreDiagnostic,
  });
})(window);
