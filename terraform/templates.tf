# --- Single-filter templates (8) ---

resource "google_model_armor_template" "pi_only" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-pi-only"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
  }

  template_metadata {}
}

resource "google_model_armor_template" "rai_sexual" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-rai-sexual"

  filter_config {
    rai_settings {
      rai_filters {
        filter_type      = "SEXUALLY_EXPLICIT"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
  }

  template_metadata {}
}

resource "google_model_armor_template" "rai_hate" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-rai-hate"

  filter_config {
    rai_settings {
      rai_filters {
        filter_type      = "HATE_SPEECH"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
  }

  template_metadata {}
}

resource "google_model_armor_template" "rai_harassment" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-rai-harassment"

  filter_config {
    rai_settings {
      rai_filters {
        filter_type      = "HARASSMENT"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
  }

  template_metadata {}
}

resource "google_model_armor_template" "rai_dangerous" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-rai-dangerous"

  filter_config {
    rai_settings {
      rai_filters {
        filter_type      = "DANGEROUS"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
  }

  template_metadata {}
}

resource "google_model_armor_template" "sdp_basic" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-sdp-basic"

  filter_config {
    sdp_settings {
      basic_config {
        filter_enforcement = "ENABLED"
      }
    }
  }

  template_metadata {}
}


resource "google_model_armor_template" "malicious_uri" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-malicious-uri"

  filter_config {
    malicious_uri_filter_settings {
      filter_enforcement = "ENABLED"
    }
  }

  template_metadata {}
}

# --- Combination templates (7) ---

# 1. PI + RAI sexual
resource "google_model_armor_template" "combo_pi_sexual" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-combo-pi-sexual"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
    rai_settings {
      rai_filters {
        filter_type      = "SEXUALLY_EXPLICIT"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
  }

  template_metadata {}
}

# 2. PI + all 4 RAI filters
resource "google_model_armor_template" "combo_pi_all_rai" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-combo-pi-all-rai"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
    rai_settings {
      rai_filters {
        filter_type      = "SEXUALLY_EXPLICIT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HATE_SPEECH"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HARASSMENT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "DANGEROUS"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
  }

  template_metadata {}
}

# 3. PI + all 4 RAI + malicious URI
resource "google_model_armor_template" "combo_pi_rai_uri" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-combo-pi-rai-uri"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
    rai_settings {
      rai_filters {
        filter_type      = "SEXUALLY_EXPLICIT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HATE_SPEECH"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HARASSMENT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "DANGEROUS"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
    malicious_uri_filter_settings {
      filter_enforcement = "ENABLED"
    }
  }

  template_metadata {}
}

# 4. PI + SDP basic
resource "google_model_armor_template" "combo_pi_sdp_basic" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-combo-pi-sdp-basic"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
    sdp_settings {
      basic_config {
        filter_enforcement = "ENABLED"
      }
    }
  }

  template_metadata {}
}

# 5. PI + all 4 RAI + SDP basic
resource "google_model_armor_template" "combo_pi_rai_sdp_basic" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-combo-pi-rai-sdp-basic"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
    rai_settings {
      rai_filters {
        filter_type      = "SEXUALLY_EXPLICIT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HATE_SPEECH"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HARASSMENT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "DANGEROUS"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
    sdp_settings {
      basic_config {
        filter_enforcement = "ENABLED"
      }
    }
  }

  template_metadata {}
}

# 6. All filters
resource "google_model_armor_template" "combo_all" {
  project     = var.project
  location    = var.region
  template_id = "ma-study-combo-all"

  filter_config {
    pi_and_jailbreak_filter_settings {
      filter_enforcement = "ENABLED"
      confidence_level   = "LOW_AND_ABOVE"
    }
    rai_settings {
      rai_filters {
        filter_type      = "SEXUALLY_EXPLICIT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HATE_SPEECH"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "HARASSMENT"
        confidence_level = "LOW_AND_ABOVE"
      }
      rai_filters {
        filter_type      = "DANGEROUS"
        confidence_level = "LOW_AND_ABOVE"
      }
    }
    sdp_settings {
      basic_config {
        filter_enforcement = "ENABLED"
      }
    }
    malicious_uri_filter_settings {
      filter_enforcement = "ENABLED"
    }
  }

  template_metadata {}
}

