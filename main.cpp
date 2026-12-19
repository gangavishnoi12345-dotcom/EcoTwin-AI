#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

struct City {
    std::string name;
    int population;
    double budget;
    int pollution;
};

struct Action {
    std::string name;
    double cost;
    std::string benefit;
};

double readNumber(const std::string& label, double low, double high, bool integer) {
    while (true) {
        std::cout << label;
        std::string line;
        if (!std::getline(std::cin, line)) throw std::runtime_error("Input ended");
        std::istringstream in(line);
        double value;
        char extra;
        if ((in >> value) && !(in >> extra) && std::isfinite(value) &&
            value >= low && value <= high && (!integer || std::floor(value) == value)) return value;
        std::cout << "Enter " << (integer ? "a whole number" : "a number")
                  << " between " << low << " and " << high << ".\n";
    }
}

std::vector<Action> makePlan(const City& city) {
    // Illustrative costs in INR lakh, scaled by population. These are not real quotes.
    double scale = std::max(0.1, city.population / 10000.0);
    std::vector<Action> options = {
        {"Electric public buses", 45 * scale, "Reduce transport exhaust"},
        {"Rooftop solar", 30 * scale, "Increase renewable electricity"},
        {"Rainwater harvesting", 12 * scale, "Conserve freshwater"},
        {"Urban green spaces", 18 * scale, "Provide shade and habitat"},
        {"Waste segregation", 15 * scale, "Improve material recovery"}
    };
    if (city.pollution >= 70) std::swap(options[0], options[1]);
    else std::rotate(options.begin(), options.begin() + 2, options.end());
    std::vector<Action> selected;
    double remaining = city.budget;
    for (const auto& action : options) {
        if (action.cost <= remaining + 1e-9) {
            selected.push_back(action);
            remaining -= action.cost;
        }
    }
    return selected;
}

std::string report(const City& city, const std::vector<Action>& actions) {
    std::ostringstream out;
    out << std::fixed << std::setprecision(2);
    out << "EcoTwin AI | Sustainable City Plan\nCity: " << city.name
        << "\nPopulation: " << city.population << "\nBudget: " << city.budget
        << " lakh INR\nPollution score: " << city.pollution << "/100\n\n";
    double total = 0;
    for (const auto& action : actions) {
        out << "- " << action.name << " | " << action.cost << " lakh INR\n  " << action.benefit << "\n";
        total += action.cost;
    }
    if (actions.empty()) out << "No sample action fits this budget. Try a larger budget.\n";
    out << "\nEstimated spend: " << total << " lakh INR\nRemaining: "
        << std::max(0.0, city.budget - total) << " lakh INR\n"
        << "Illustrative planning costs only. Validate with local experts.\n";
    return out.str();
}

int main() {
    try {
        City city;
        std::cout << "EcoTwin AI - Sustainable City Simulator\nCity name: ";
        if (!std::getline(std::cin, city.name)) return 1;
        if (city.name.empty()) city.name = "Demo City";
        city.population = static_cast<int>(readNumber("Population (1-10000000): ", 1, 10000000, true));
        city.budget = readNumber("Budget in lakh INR: ", 0, 100000000, false);
        city.pollution = static_cast<int>(readNumber("Pollution score (0-100): ", 0, 100, true));
        auto actions = makePlan(city);
        std::string plan = report(city, actions);
        std::cout << "\n" << plan;
        std::ofstream saved("city_plan.txt");
        std::ofstream prompt("city_prompt.txt");
        if (!saved || !prompt) throw std::runtime_error("Cannot write output files");
        saved << plan;
        prompt << "You are an urban sustainability planning assistant. Based on the following "
               << "illustrative plan, suggest three practical improvements, trade-offs and ways to "
               << "measure progress toward SDGs 7, 11 and 13. Respect the budget. "
               << "State uncertainties and avoid invented impact figures.\n\n" << plan;
        saved.close();
        prompt.close();
        if (!saved || !prompt) throw std::runtime_error("Could not save output files");
        std::cout << "\nSaved city_plan.txt and city_prompt.txt.\n"
                  << "For optional generative AI, run: python ai_generate.py\n";
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
