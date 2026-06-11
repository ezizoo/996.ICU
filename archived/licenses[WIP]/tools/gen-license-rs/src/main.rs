use clap::*;
use std::collections::HashMap;
use std::fs::OpenOptions;
use std::io::Write;
use std::process;

/*

usage: 

[generate a mit LICENSE file in current directory]
gen-license-rs mit  

[list license types]
gen-license-rs --list

[generate license with 996ICU]
gen-license-rs mit --996icu en-us
gen-license-rs mit --996icu zh-cn

[show help]
gen-license-rs -h

[show version]
gen-license-rs -V

*/
fn main() {
     let all_licenses: HashMap<&'static str, &'static str> = {
          let mut ans = HashMap::new();
          ans.insert("agpl-3.0", include_str!("licenses/agpl-3.0.txt"));
          ans.insert("apache-2.0", include_str!("licenses/apache-2.0.txt"));
          ans.insert("bsd-2-clause", include_str!("licenses/bsd-2-clause.txt"));
          ans.insert("bsd-3-clause", include_str!("licenses/bsd-3-clause.txt"));
          ans.insert("epl-2.0", include_str!("licenses/epl-2.0.txt"));
          ans.insert("gpl-2.0", include_str!("licenses/gpl-2.0.txt"));
          ans.insert("gpl-3.0", include_str!("licenses/gpl-3.0.txt"));
          ans.insert("lgpl-2.1", include_str!("licenses/lgpl-2.1.txt"));
          ans.insert("lgpl-3.0", include_str!("licenses/lgpl-3.0.txt"));
          ans.insert("mit", include_str!("licenses/mit.txt"));
          ans.insert("mpl-2.0", include_str!("licenses/mpl-2.0.txt"));
          ans.insert("unlicenses", include_str!("licenses/unlicenses.txt"));
          ans.insert("996icu-0.1", include_str!("licenses/996icu-0.1.txt"));
          ans
     };
     let all_icus: HashMap<&'static str, &'static str> = {
          let mut ans = HashMap::new();
          ans.insert("en-us", include_str!("licenses/996.icu.template.en-us.txt"));
          ans.insert("zh-cn", include_str!("licenses/996.icu.template.zh-cn.txt"));
          ans
     }; 
     let app = App::new(crate_name!())
          .version(crate_version!())
          .author(crate_authors!())
          .about(crate_description!())
          .arg(Arg::with_name("license-type")
               .value_name("LICENSE TYPE")
               .takes_value(true)
               .help("the license type you want to generate"))
          .arg(Arg::with_name("list")
               .short("l")
               .long("list")
               .help("show supported license types"))
          .arg(Arg::with_name("996icu")
               .long("996icu")
               .takes_value(true)
               .value_name("LANGUAGE")
               .help("expand license with 996ICU license, choose a language parameter or default zh-cn"))
          ;
     let mut write_buf = vec![0u8; 4096];
     if let Err(e) = app.write_help(&mut write_buf) {
          eprintln!("error: failed to generate help message: {}", e);
          process::exit(1);
     }
     let help_msg = String::from_utf8_lossy(&write_buf);
     let matches = app.get_matches();
     if matches.is_present("list") {
          for license in all_licenses.keys() {
               println!("{}", license);
          }
          return;
     }
     let license_type = if let Some(t) = matches.value_of("license-type") { t } 
     else {
          println!("{}", help_msg);
          return;
     };
     if let Some(&content) = all_licenses.get(&license_type) {
          let mut file = match OpenOptions::new()
               .write(true)
               .create(true)
               .open("LICENSE") {
               Ok(f) => f,
               Err(e) => {
                    eprintln!("error: failed to open or create LICENSE file: {}", e);
                    process::exit(1);
               }
          };
          let output = if let Some(icu) = matches.value_of("996icu") {
               let template = match icu.trim().to_lowercase().as_str() {
                    "zh" | "zh-cn" | "zh-hans" => match all_icus.get("zh-cn") {
                         Some(t) => t,
                         None => {
                              eprintln!("error: zh-cn template not found");
                              process::exit(1);
                         }
                    },
                    "" | "en" | "en-us" => match all_icus.get("en-us") {
                         Some(t) => t,
                         None => {
                              eprintln!("error: en-us template not found");
                              process::exit(1);
                         }
                    },
                    _ => {
                         eprintln!("error: invalid language choice '{}'", icu);
                         eprint!("note: choose one from (");
                         for license in all_icus.keys() {
                              eprint!("'{}', ", license)
                         }
                         eprintln!(")");
                         eprintln!("help: use '-h' for more information");
                         process::exit(1);
                    }
               };
               template
                    .replace("{other}", license_type)
                    .replace("{content}", content)
          } else {
               String::from(content)
          };
          if let Err(e) = file.write_fmt(format_args!("{}", output)) {
               eprintln!("error: failed to write to LICENSE file: {}", e);
               process::exit(1);
          }
     } else {
          eprintln!("error: invalid license choice '{}'", license_type);
          eprint!("note: choose one from (");
          for license in all_licenses.keys() {
               eprint!("'{}', ", license)
          }
          eprintln!(")");
          eprintln!("help: use '-h' for more information");
          process::exit(1);
     }
}
