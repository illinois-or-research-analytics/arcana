#include <iostream>

#include "INIReader.h"
#include "abm.h"
#include "argparse.hpp"
#include "distributed/cluster_coordinator.h"

int main(int argc, char *argv[]) {
  distributed::ClusterCoordinator coordinator;
  coordinator.Init(argc, argv);

  argparse::ArgumentParser main_program("abm");

  main_program.add_description("Agent Based Modelling");
  main_program.add_argument("--config")
      .required()
      .help(".ini Configuration file. Example provided in docs/");
  main_program.add_argument("--storage-backend")
      .default_value(std::string("ladybug"))
      .help("Storage backend: ladybug or legacy");
  main_program.add_argument("--db-path")
      .default_value(std::string(""))
      .help("Path to LadyBugDB storage directory");

  try {
    main_program.parse_args(argc, argv);
  } catch (const std::runtime_error &err) {
    std::cerr << err.what() << std::endl;
    std::cerr << main_program;
    return 1;
  }
  std::string config_file = main_program.get<std::string>("--config");
  INIReader reader(config_file);
  int error_code = reader.ParseError();
  if (error_code != 0) {
    std::cout << reader.ParseErrorMessage() << std::endl;
    ;
    return 1;
  }
  const std::unordered_map<std::string, std::vector<std::string>>
      required_params = {
          {"Environment",
           {"edgelist", "nodelist", "out_degree_bag", "recency_table",
            "planted_nodes", "growth_rate", "num_cycles", "recency_bins",
            "start_from_checkpoint"}},
          {"Agent",
           {"fully_random_citations",
            "preferential_weight",
            "fitness_weight",
            "num_authors_weight",
            "author_reputation_weight",
            "fitness_value_min",
            "fitness_value_max",
            "fitness_lag_duration_min",
            "fitness_lag_duration_max",
            "fitness_peak_duration_min",
            "fitness_peak_duration_max",
            "same_year_citations",
            "neighborhood_sample",
            "num_authors_bag",
            "author_max_lifetime",
            "cartel_outdegree_proportion",
            "null_cartel",
            "clonal_cartel_agent_file",
            "alpha",
            "use_alpha",
            "in_degree_threshold",
            "fitness_threshold",
            "recency_threshold",
            "non_random_generator_probability"}},
          {"General",
           {"output_file", "auxiliary_information_file", "log_file",
            "num_processors", "log_level"}}};
  for (auto const &[section_name, section_expected_variables] :
       required_params) {
    if (!reader.HasSection(section_name)) {
      std::cerr << "Required section: " + section_name + " is missing"
                << std::endl;
      std::cerr << "The list of required sections is: ";
      bool first = true;
      for (auto const &[diagnostic_section_name,
                        diagnostic_section_expected_variables] :
           required_params) {
        if (first) {
          first = false;
        } else {
          std::cerr << ", ";
        }
        std::cerr << diagnostic_section_name;
      }
      std::cerr << std::endl;
      exit(1);
    }
    for (auto const &section_expected_variable : section_expected_variables) {
      if (!reader.HasValue(section_name, section_expected_variable)) {
        std::cerr << "Required value: " + section_expected_variable +
                         " in section: " + section_name + " is missing"
                  << std::endl;
        std::cerr << "The list of required variables for section " +
                         section_name + " is: ";
        bool first = true;
        for (auto const &diagnostic_section_expected_variable :
             section_expected_variables) {
          if (first) {
            first = false;
          } else {
            std::cerr << ", ";
          }
          std::cerr << diagnostic_section_expected_variable;
        }
        std::cerr << std::endl;
        exit(1);
      }
    }
  }

  std::string edgelist = reader.Get("Environment", "edgelist", "");
  std::string nodelist = reader.Get("Environment", "nodelist", "");
  std::string out_degree_bag = reader.Get("Environment", "out_degree_bag", "");
  std::string recency_table = reader.Get("Environment", "recency_table", "");
  std::string planted_nodes = reader.Get("Environment", "planted_nodes", "");
  std::string community_assignment =
      reader.Get("Environment", "community_assignment", "");
  double growth_rate = reader.GetReal("Environment", "growth_rate", -42);
  int num_cycles = reader.GetInteger("Environment", "num_cycles", -42);
  double fully_random_citations =
      reader.GetReal("Agent", "fully_random_citations", -42);
  double preferential_weight =
      reader.GetReal("Agent", "preferential_weight", -42);
  double fitness_weight = reader.GetReal("Agent", "fitness_weight", -42);
  double num_authors_weight =
      reader.GetReal("Agent", "num_authors_weight", -42);
  double author_reputation_weight =
      reader.GetReal("Agent", "author_reputation_weight", -42);
  int fitness_value_min = reader.GetInteger("Agent", "fitness_value_min", -42);
  int fitness_value_max = reader.GetInteger("Agent", "fitness_value_max", -42);
  int fitness_lag_duration_min =
      reader.GetInteger("Agent", "fitness_lag_duration_min", -42);
  int fitness_lag_duration_max =
      reader.GetInteger("Agent", "fitness_lag_duration_max", -42);
  int fitness_peak_duration_min =
      reader.GetInteger("Agent", "fitness_peak_duration_min", -42);
  int fitness_peak_duration_max =
      reader.GetInteger("Agent", "fitness_peak_duration_max", -42);
  double minimum_preferential_weight =
      reader.GetReal("Agent", "minimum_preferential_weight", -42); // unused
  double minimum_fitness_weight =
      reader.GetReal("Agent", "minimum_fitness_weight", -42); // unused
  double same_year_citations =
      reader.GetReal("Agent", "same_year_citations", -42);
  int neighborhood_sample =
      reader.GetInteger("Agent", "neighborhood_sample", -42);
  std::string num_authors_bag = reader.Get("Agent", "num_authors_bag", "");
  int author_max_lifetime =
      reader.GetInteger("Agent", "author_max_lifetime", -42);
  double cartel_outdegree_proportion =
      reader.GetReal("Agent", "cartel_outdegree_proportion", -42);
  std::string null_cartel_string = reader.Get("Agent", "null_cartel", "");
  bool null_cartel = false;
  if (null_cartel_string == "true") {
    null_cartel = true;
  } else if (null_cartel_string == "false") {
    null_cartel = false;
  } else {
    std::cerr
        << "Valid values for required flag null_cartel are 'true' or 'false'"
        << std::endl;
    std::cerr << null_cartel_string + " is invalid" << std::endl;
    return 1;
  }
  double alpha = reader.GetReal("Agent", "alpha", -42);
  // Optional bounds for the per-agent random alpha (only valid with alpha=-1).
  // Unset (-42) means the default: uniform on [0, 1].
  double minimum_alpha = reader.GetReal("Agent", "minimum_alpha", -42);
  double maximum_alpha = reader.GetReal("Agent", "maximum_alpha", -42);
  bool alpha_bounds_set = (minimum_alpha != -42) || (maximum_alpha != -42);
  if (alpha_bounds_set) {
    if (alpha != -1) {
      std::cerr << "minimum_alpha/maximum_alpha require alpha=-1 (random alpha "
                   "per agent); alpha is fixed here"
                << std::endl;
      return 1;
    }
    double lo = (minimum_alpha == -42) ? 0.0 : minimum_alpha;
    double hi = (maximum_alpha == -42) ? 1.0 : maximum_alpha;
    if (lo < 0.0 || hi > 1.0 || lo > hi) {
      std::cerr << "Need 0 <= minimum_alpha <= maximum_alpha <= 1; got "
                << lo << " and " << hi << std::endl;
      return 1;
    }
  }
  std::string use_alpha_string = reader.Get("Agent", "use_alpha", "");
  bool use_alpha = false;
  if (use_alpha_string == "true") {
    use_alpha = true;
  } else if (use_alpha_string == "false") {
    use_alpha = false;
  } else {
    std::cerr
        << "Valid values for required flag use_alpha are 'true' or 'false'"
        << std::endl;
    return 1;
  }
  int in_degree_threshold =
      reader.GetInteger("Agent", "in_degree_threshold", -42);
  int fitness_threshold = reader.GetInteger("Agent", "fitness_threshold", -42);
  int recency_threshold = reader.GetInteger("Agent", "recency_threshold", -42);
  double non_random_generator_probability =
      reader.GetReal("Agent", "non_random_generator_probability", -42);
  int theta = reader.GetInteger("Agent", "theta", -42);
  // Optional score exponents: score(x) = max(x^exponent, 1) + score_offset. score_exponent sets all four;
  // a per-score key overrides it. Defaults (3 and 1) reproduce the previous constants.
  double score_exponent = reader.GetReal("Agent", "score_exponent", 3);
  double pa_exponent = reader.GetReal("Agent", "pa_exponent", score_exponent);
  double fitness_exponent =
      reader.GetReal("Agent", "fitness_exponent", score_exponent);
  double num_authors_exponent =
      reader.GetReal("Agent", "num_authors_exponent", score_exponent);
  double author_reputation_exponent =
      reader.GetReal("Agent", "author_reputation_exponent", score_exponent);
  double score_offset = reader.GetReal("Agent", "score_offset", 1);
  // Optional: how in-degree and fitness criteria combine for non-random generator eligibility.
  // "and" (default) = both; "or" = either.
  std::string generator_eligibility =
      reader.Get("Agent", "generator_eligibility", "and");
  if (generator_eligibility == "") {
    generator_eligibility = "and";
  }
  // Optional: restrict generators to agents. "all" (default), "agents_eligible", or "agents".
  std::string generator_pool = reader.Get("Agent", "generator_pool", "all");
  if (generator_pool == "") {
    generator_pool = "all";
  }
  // Optional: with an agents-only pool, seeds are removed from the eligible set once agents are at least
  // this share of it.
  double generator_pool_min_agent_share =
      reader.GetReal("Agent", "generator_pool_min_agent_share", 0.1);
  // Optional: once the agents-only pool has been switched on, it stays on for the rest of the run.
  bool generator_pool_latch =
      reader.GetBoolean("Agent", "generator_pool_latch", false);
  std::string start_from_checkpoint_string =
      reader.Get("Environment", "start_from_checkpoint", "");
  bool start_from_checkpoint = false;
  if (start_from_checkpoint_string == "true") {
    start_from_checkpoint = true;
  } else if (start_from_checkpoint_string == "false") {
    start_from_checkpoint = false;
  } else {
    std::cerr << "Valid values for required flag start_from_checkpoint are "
                 "'true' or 'false'"
              << std::endl;
    std::cerr << start_from_checkpoint_string + " is invalid" << std::endl;
    return 1;
  }
  std::string recency_bins = reader.Get("Environment", "recency_bins", "");
  std::string output_file = reader.Get("General", "output_file", "");
  std::string clonal_cartel_agent_file =
      reader.Get("Agent", "clonal_cartel_agent_file", "");
  std::string auxiliary_information_file =
      reader.Get("General", "auxiliary_information_file", "");
  std::string log_file = reader.Get("General", "log_file", "");
  int num_processors = reader.GetInteger("General", "num_processors", -42);
  int log_level = reader.GetInteger("General", "log_level", -41);

  std::string storage_backend = reader.Get("General", "storage_backend", "ladybug");
  std::string db_path = reader.Get("General", "db_path", "./ladybug_data");
  bool use_distributed = reader.GetBoolean("General", "use_distributed", false);
  int ghost_hub_threshold = reader.GetInteger("General", "ghost_hub_threshold", 100);
  double wall_clock_limit = reader.GetReal("General", "wall_clock_limit", 0.0);
  int age_damping_start = reader.GetInteger("Agent", "age_damping_start", -1);
  double age_damping_tau = reader.GetReal("Agent", "age_damping_tau", 10.0);
  double age_damping_min_exponent =
      reader.GetReal("Agent", "age_damping_min_exponent", 0.0);
  int max_citable_age = reader.GetInteger("Agent", "max_citable_age", -1);
  bool unbinned_age_sampling =
      reader.GetBoolean("Agent", "unbinned_age_sampling", false);
  double pa_weight_mean = reader.GetReal("Agent", "pa_weight_mean", -1);
  double fit_weight_mean = reader.GetReal("Agent", "fit_weight_mean", -1);
  double na_weight_mean = reader.GetReal("Agent", "na_weight_mean", -1);
  double ar_weight_mean = reader.GetReal("Agent", "ar_weight_mean", -1);
  double weight_concentration =
      reader.GetReal("Agent", "weight_concentration", 20.0);
  double neighborhood_recency_lambda =
      reader.GetReal("Agent", "neighborhood_recency_lambda", -1.0);
  int neighborhood_prepool_factor =
      reader.GetInteger("Agent", "neighborhood_prepool_factor", 1);

  if (main_program.is_used("--storage-backend")) {
    storage_backend = main_program.get<std::string>("--storage-backend");
  }
  if (main_program.is_used("--db-path") && !main_program.get<std::string>("--db-path").empty()) {
    db_path = main_program.get<std::string>("--db-path");
  }

  if (coordinator.GetWorldSize() > 1) {
    use_distributed = true;
    db_path = db_path + "_rank_" + std::to_string(coordinator.GetRank());
    log_file = log_file + "_rank_" + std::to_string(coordinator.GetRank());
  }

  SimulationConfig config;
  config.edgelist = edgelist;
  config.nodelist = nodelist;
  config.out_degree_bag = out_degree_bag;
  config.recency_table = recency_table;
  config.recency_bins = recency_bins;
  config.alpha = alpha;
  config.minimum_alpha = minimum_alpha;
  config.maximum_alpha = maximum_alpha;
  config.use_alpha = use_alpha;
  config.start_from_checkpoint = start_from_checkpoint;
  config.planted_nodes = planted_nodes;
  config.community_assignment = community_assignment;
  config.fully_random_citations = fully_random_citations;
  config.preferential_weight = preferential_weight;
  config.fitness_weight = fitness_weight;
  config.num_authors_weight = num_authors_weight;
  config.author_reputation_weight = author_reputation_weight;
  config.fitness_value_min = fitness_value_min;
  config.fitness_value_max = fitness_value_max;
  config.fitness_lag_duration_min = fitness_lag_duration_min;
  config.fitness_lag_duration_max = fitness_lag_duration_max;
  config.fitness_peak_duration_min = fitness_peak_duration_min;
  config.fitness_peak_duration_max = fitness_peak_duration_max;
  config.minimum_preferential_weight = minimum_preferential_weight;
  config.minimum_fitness_weight = minimum_fitness_weight;
  config.in_degree_threshold = in_degree_threshold;
  config.fitness_threshold = fitness_threshold;
  config.recency_threshold = recency_threshold;
  config.non_random_generator_probability = non_random_generator_probability;
  config.theta = theta;
  config.pa_exponent = pa_exponent;
  config.fitness_exponent = fitness_exponent;
  config.num_authors_exponent = num_authors_exponent;
  config.author_reputation_exponent = author_reputation_exponent;
  config.score_offset = score_offset;
  config.generator_eligibility = generator_eligibility;
  config.generator_pool = generator_pool;
  config.generator_pool_min_agent_share = generator_pool_min_agent_share;
  config.generator_pool_latch = generator_pool_latch;
  config.growth_rate = growth_rate;
  config.num_cycles = num_cycles;
  config.same_year_citations = same_year_citations;
  config.neighborhood_sample = neighborhood_sample;
  config.num_authors_bag = num_authors_bag;
  config.author_max_lifetime = author_max_lifetime;
  config.cartel_outdegree_proportion = cartel_outdegree_proportion;
  config.null_cartel = null_cartel;
  config.output_file = output_file;
  config.clonal_cartel_agent_file = clonal_cartel_agent_file;
  config.auxiliary_information_file = auxiliary_information_file;
  config.log_file = log_file;
  config.num_processors = num_processors;
  config.log_level = log_level;
  config.storage_backend = storage_backend;
  config.db_path = db_path;
  config.use_distributed = use_distributed;
  config.ghost_hub_threshold = ghost_hub_threshold;
  config.wall_clock_limit = wall_clock_limit;
  config.age_damping_start = age_damping_start;
  config.age_damping_tau = age_damping_tau;
  config.age_damping_min_exponent = age_damping_min_exponent;
  config.max_citable_age = max_citable_age;
  config.unbinned_age_sampling = unbinned_age_sampling;
  if (pa_weight_mean >= 0 || fit_weight_mean >= 0 || na_weight_mean >= 0 ||
      ar_weight_mean >= 0) {
    config.weight_means = {std::max(pa_weight_mean, 0.0),
                           std::max(fit_weight_mean, 0.0),
                           std::max(na_weight_mean, 0.0),
                           std::max(ar_weight_mean, 0.0)};
  }
  config.weight_concentration = weight_concentration;
  config.neighborhood_recency_lambda = neighborhood_recency_lambda;
  config.neighborhood_prepool_factor = neighborhood_prepool_factor;

  ABM *abm = new ABM(config);
  abm->coordinator = std::move(coordinator);
  int ret = abm->main();
  delete abm;
  return ret;
}
