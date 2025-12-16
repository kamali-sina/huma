# huma

This repository holds the code and evaluation materials for the paper "Huma: Censorship Circumvention via Web Protocol Tunneling with Deferred Traffic Replacement". Throughout the following sections, we will go over the steps to run the system and test it. If you end up using our code for your experiments, please cite our work as follows:

```
@inproceedings{kamali_ndss26,
  title={Huma: Censorship Circumvention via Web Protocol Tunneling with Deferred Traffic Replacement},
  author={Kamali, Sina and Barradas, Diogo},
  booktitle={Proceedings of the 33rd Symposium on Network and Distributed Systems Security},
  year={2026},
  address={San Diego, CA, USA}
}
```

## 1. Running the system

### Pre-requisites

All you need to run Huma is a computer capable of running `Docker` and `Python@3.11.8`. Docker is required to run the system itself, and a local installation of Python will be used to run the code for the evaluation, to provide a more interactive approach to running the tests. Huma's evaluation also depends on using `tcpdump` and `curl`, but in case you don't have it installed, our setup script installs it automatically for you. Keep in mind that you will have to enter your password for the installation (sudo access required). After installing Python, navigate to the root directory of the provided repository. Here, a `setup.sh` file is provided, which installs the components that are needed outside of Docker containers to run the tests, alongside downloading the dataset Huma uses for its OUS and placing it in the correct directory. We note that the provided setup file assumes a Debian-based Linux distribution to install the required packages via ``apt``.  To run `setup.sh`, you can use the following command:

```bash
bash setup.sh
```

Upon successful completion, you should see the following message:

> Done! All prerequisites have been installed.

Once the script exits successfully, you are ready to run the system. All the Python libraries needed to run the evaluations have been installed in a virtual environment named `venv`, which has been automatically activated. Keep this in mind in case you close your terminal for future use during the evaluations. In case you close your terminal session, use the following command to activate the virtual environment again:

```bash
source venv/bin/activate
```

### Running the code

To deploy all Huma components, first, navigate to the root project directory. Here, you will run the use of the Docker Compose file provided to run an instance of all the components of the system at once. This command will create a container containing the *decoy website*, one with the *shade proxy*, one containing a Redis instance, and finally, one with the client. The decoy website is a simple website that allows the submission of reviews created in Django. Upon successful creation, the client automatically runs a fetch of `"https://cnn.com"` through the decoy website as a sanity check.

The workflow of the project on a high level is as follows: the user's request will be sent to the decoy website embedded within a benign request, then forwarded to the shade proxy to be fetched from the web. The shade proxy fulfils the request, encrypts the response, and chunks it into smaller sizes. Then sends back the chunks to the decoy website. Then, the response will be fitted into benign-looking webpages within the decoy website, to be prepared to be fetched by the client. Finally, the client will send a follow-up request to the decoy website, only to receive the response to the original request embedded in the leaf nodes of the response. If the response is unfinished, the client will issue more follow-up requests to retrieve the complete response (as the response might be large enough that it does not fit within a single page). In the example of `cnn.com`, the website is large enough that it will be sent back using two pages. Finally, the client will reconstruct the response before decrypting it and writing it to a file.

To deploy the components of the project and go through the above workflow, run the following command:

```bash
docker compose up  --build
```

Note that you might have to add `sudo` to the above command if you haven't set that up on Linux.

After images finish building and run, if the last client line is the line below, the code has successfully run and the client was able to go through the decoy website to fetch "cnn.com".

> client_app              | fetched 2 files!!!

## 2. Evaluation

Huma's evaluation consists of four main tests. The following sections detail how to run or re-evaluate the results for each of these tests.

### I. Resistance to Content Fingerprinting (E1)

The test for resistance to content fingerprinting (Section V.C in the paper) aims to choose an optimal chunk size for the chunking process at the shade proxy, to hide the contents of the website. To do so, we used the data from the top 100 Tranco websites, chunked them to various chunk sizes, and finally used a fingerprinting technique to see if a potentially malicious decoy website could infer the contents of the response. This test is one of the easiest to run, as all that needs to be done is to navigate to the following directory in the repository:

```bash
cd evaluation/contentFingerprinting/
```

The evaluation file is: `DW_FP_notebook.ipynb`. This notebook contains all the code required to generate the graph seen in Fig.4 from the paper. This graph shows that the more we increase the chunk size, the lower the fingerprinting's accuracy. Using this graph, we chose the chunk size of 2MB in our other tests. If you want to examine the code, using the notebook version is much cleaner, but we have also provided an "all-in-one" Python version that can be easily used to generate the output figure called `DW_FP_onefile.py`. Simply run all cells from the notebook, or run the all-in-one file and wait for the completion. Running the all-in-one file can be done using the following command:

```bash
python3 DW_FP_onefile.py
```

Keep in mind the test will take around 10 minutes to finish, depending on the machine it's being run on.

### II. Resistance to Traffic and Behavior Fingerprinting (E2 and E3)

We have two tests to showcase Huma's resistance to traffic fingerprinting (section V.D of the paper). 

The first test aims to showcase Huma's unobservability against a censor who is monitoring the link between the client and the decoy website. To this end, we connected a Huma client to a decoy website and requested an arbitrary target through it 100 times. Then we used a benign client that requested a page from the decoy website (the same page that was being used to embed the responses to the Huma client's requests) 100 times. Finally, we used two tests to compare the distribution of the resulting data: 1. a classifier that tries to tell the two cases apart, and 2. a statistical KS test.

Our second test aims to showcase the similarity between the OUS-generated data for a user and their real browsing behavior. To this end, we trained an OUS and sampled data for the same duration as the user data. Then, using cross-validation, we ran a classifier to tell the two data apart, to showcase the Huma OUS's resistance to detection. We also ran this using a large user base (all users who had more browsing data than the median), to check the effects of a larger group size on the results.

Our final test is Huma's behavioral realism, which aims to examine the extent of Huma's evasion when facing an adversary that can profile the user's activity prior to and post-Huma usage. To perform this test, we first pick 100 random users who have more active days than the median (18 days in our dataset). Then, we created a personal profile for each of these 18 users, and then trained an OUS on the corresponding data. This OUS is then used to create synthetic browsing data, which will finally be used by a classifier to try to classify genuine vs. synthetic data. Our results reveal that the adversary is unable to do so without incurring a high rate of false positives.

#### A. Unobservability (E2)

To run the unobservability test (section V.D of the paper), navigate to the following directory in the repository:

```bash
cd evaluation/unobservability
```

Our unobservability tests were done resorting to network traffic collected from machines located in various parts of the world. For easing reproducibility of our results, we have included the same traces collected as part of our data collection process (in the form of .csv files) in this folder. The easy way to verify our system is to run the test using these values. However, in case one would like to re-run the whole raw performance scripts from scratch using clients in various locations, we'd be happy to re-rent VMs in the same provider/locations we used to run our experiments.

The following code uses the traces from the 3 countries we ran tests in (the US, India, and Germany) to print the two-sided KS test scores and the cross-validation scores of the fingerprinting predictor for each of them. These numbers are the numbers reported in Section V.D of the paper (Table II). To run the tests, simply run:

```bash
python3 run_all_unobservability.py
```

The results of the fingerprinting model are represented both in cv=5 and cv=10. A higher number of cross validation folds generally provides lower variance on the classifier’s accuracy while increasing computation time in exchange.

##### OPTION 1: Gathering the unobservability data using self-rented machines

To run the unobservability test, you first have to rent three (four) machines. One for the client (which should be either in US-East, Germany, or India to replicate respective results), one for the decoy website (in US-East), one for the shade proxy (also in US-East), and one for the target website (also in US-East). We have already set up the target website for our current experiments. Please refer to **Section 4** for the address.

Before running the client (which runs the experiment), you should first set up the DW and the SP. To do so, please refer to **Section 3. Running the SP and DW on separate servers**.

After the SP and the DW are up and running, SSH into the client machine and navigate to the `client` folder and run the following two commands to start the test. These commands will build the client Docker image and then run the unobservability test.

```bash
docker build -t client_unobs_image -f ClientUnobservabilityDockerfile .
docker run -d -e DW_ADDRESS=<address_for_DW> --name client_unobs_container client_unobs_image 
```

Upon running this test, the results in the unobservability folder mentioned in **Section 2.II.A. Unobservability** will be recreated. You can then use these results by following the same code above to run the classifier and assess the prediction results. 

##### OPTION 2: Gathering the unobservability data using our setup

First, use the information provided in **Section 4** to setup the DW, SP, and client. Then, after running the SP and DW, run the experiment using:

```bash
python3 client.py unobservability
```

The results of this test will be stored in the output folder. This folder contains the trace information of the runs (similar to the folders we provided in the evaluation folder: `evaluation/unobservability/results_india_obs`). This data can then be copied to the `evaluation/unobservability` folder to be tested for observability (you can use the `zip` and `scp` commands to compress and download the folder respectively. You can also copy it locally on the machine, and run the rest of the experiment on there too).

#### B. Behavioral Realism (E3)

To perform the behavior Realism test, you first have to navigate to the corresponding folder:

```bash
cd evaluation/OUS
```

A large part of the runtime for this test is training the OUS models. You can avoid this by using the pre-trained models that we have included with the new artifacts. If one decides to re-run the training process as well, one can simply do so by removing the `synthesizers`, `gen_dfs`, and `dataframes` folders before running the code.

Our experiment will pick 100 random users, train an OUS for every one of them, and then use that data to run a classifier before finally plotting the results. This is a long test, and we recommend using a GPU-enabled machine for running this test, although it can run perfectly fine on other machines too. Our code is available in the `"EvalOUSMulti.ipynb"` notebook. Similar to the evaluation in Sec 2.I, we have also provided an all-in-one `.py` version of the code for ease of use. To run the experiment, simply run:

```bash
python3 EvalOUSMulti_onefile.py
```

This experiment will output the ROC curve of the classifier, which is similar to the one seen in Fig. 5.

### III. Network Performance (E4 and E5)

This section includes the tests performed for the performance evaluation (section V.E of the paper). This section consists of two tests.

The first test consists of fetching target webpages of various sizes from a DW serving pages of various sizes. To be exact, both the target webpage and the DW page can be either small (1.3MB), medium (3.2MB), or large (9.2MB). The sizes were chosen based on the sizes of the top 100 websites. During this test, we fetched each target - DW size combination 100 times, from each of the servers (located in the US, India, and Germany). The results for these tests, as well as the traces (in .pkl format), are available, which are the values showcased in Table III.

The second test evaluates the potential throughput Huma can achieve using the two available OUS options. For this test, we chose three users and based our tests on them: A user who has low daily activity, one with medium activity, and one with high activity. In practice, these users are the 25th, 50th, and 75th percentiles of users based on their daily activities. We then used these users to estimate the number of page fetches per day they have, and used those numbers to calculate how many pages of various sizes they can fetch per day, and plotted these values in two separate graphs showcased in Fig. 6 and Fig. 10.

#### A. Raw Overheads (E4)

To view the raw overheads test, navigate to the following directory in the repository:

```bash
cd evaluation/throughput/throughput_results
```

Our raw overhead tests were done resorting to network traffic collected from machines located in various parts of the world. For easing reproducibility of our results, we have included the same exact traces collected as part of our data collection process (in the form of .pkl files) in this folder. The easy way to verify our system is to go through these values to verify the values shown in the following files: `germany_results_throughput.txt`, `india_results_throughput.txt`, and `us_results_throughput.txt`. However, in case one would like to re-run the whole raw performance scripts from scratch using clients in various locations, one can re-rent VMs in the same provider/locations we used to run our experiments.

##### OPTION 1: Gathering the data for the raw throughput experiment using your own servers

To run the throughput test, you first have to rent three (four) machines. One for the client (which should be either in US-East, Germany, or India to replicate respective results), one for the decoy website (in US-East), one for the shade proxy (also in US-East), and one for the target website (also in US-East). We have already set up the target website for our current experiments. Please refer to **Section 4** for the address.

Before running the client (which runs the experiment), you should first set up the DW and the SP. To do so, please refer to **Section 3. Running the SP and DW on separate servers**.

After the SP and the DW are up and running, SSH into the client machine and navigate to the `client` folder and run the following two commands to start the test. These commands will build the client Docker image and then run the unobservability test.

```bash
docker build -t client_throughput_image -f ClientThroughputDockerfile .
docker run -d -e DW_ADDRESS=<address_for_DW> --name client_throughput_container client_throughput_image 
```

Upon running this test, the results are in the Raw Overhead folder mentioned in **Section 2.III.A. Raw Overheads** will be recreated.

##### OPTION 2: Gathering the data for the raw throughput experiment using our setup

First, use the information provided in **Section 4** to setup the DW, SP, and client. Then, after running the SP and DW, run the experiment using:

```bash
python3 python3 client.py throughput
```

 The results of this test will be stored in the throughput_times folder, and a summary can be found in the results_throughput.txt file (this information will also be printed to stdout). The data in the results_throughput.txt is the same data used to fill out the throughput table (Table III) in our paper (similar to the data we provided in `evaluation/throughput/throughput_results/india_results_throughput.txt`).

#### B. Raven & OUStral OUS Performances (E5)

The test for Raven & OUStral performances (Section V.E and Appendix C.B. in the paper) aims to measure the amount of potential performance when using Raven and OUStral OUSs with Huma. To view the tests, navigate to the following directory in the repository:

```bash
cd evaluation/OUS/
```

Here, our code is available in the `"OUS_DE.ipynb"` notebook. Similar to the evaluation in Sec 2.I, we have also provided an all-in-one `.py` version of the code for ease of use. This code calculates the potential number of page fetches for users with different levels of activity and different sizes of pages (with the same previously mentioned categories of small, medium, and large). Finally, this code will generate the graphs seen in Fig. 6 and 10 of our paper, under the names: `raven_ous_all_in_one_pages_fetched_per_day.pdf`, `oustral_all_in_one_pages_fetched_per_day.pdf`. Keep in mind that OUStral is a probabilistic agent; thus, Fig. 10 might not exactly resemble the results of the code. To run the tests, run:

```bash
python3 OUS_DE_onefile.py
```

Keep in mind that the figures will also be saved in PDF format alongside the code.

### IV. Scalability (E6)

The scalability test aims to test Huma's performance and resource usage when used under heavy user load. This is a rather simple test to run after the newly updated automation. This test happens among 4 separate machines: 1. DW, 2. SP, 3. Client 1, and 4. Client 2. We assume that the reviewers have added ssh configs for the aforementioned machines on their local systems, using the machine information provided to them. To run the test, navigate to the evaluation folder:

```bash
cd evaluation/scalability
```

Then, edit `settings.py` and add the names for the aforementioned 4 machines which you used in your ssh config file, located in `~/.ssh/config` (if you have not created a config, please do). Our ssh config for the tests are as follows:

```config
Host decoy-website
  HostName <decoy_website_ip>
  User root
  IdentityFile ~/.ssh/<key_name>
  IdentitiesOnly yes

Host shade-proxy
  HostName <shade_proxy_ip>
  User root
  IdentityFile ~/.ssh/<key_name>
  IdentitiesOnly yes

Host ndssrev-grunt4
   HostName <first_client_ip>
   User ndssrev
   IdentityFile ~/.ssh/<key_name>
   ProxyCommand ssh -q -W %h:%p <jump_server_name> # Optional, if using a jump server

Host ndssrev-grunt5
   HostName <second_client_ip>
   User ndssrev
   IdentityFile ~/.ssh/<key_name>
   ProxyCommand ssh -q -W %h:%p <jump_server_name> # Optional, if using a jump server
```

After editing the settings file, run the following command to run the experiment. This file contains all the commands for running the experiments, collecting the data, and then plotting the results.

```bash
python3 orchestrate.py
```

Upon completion, this experiment will generate the graphs seen in Fig. 7 under the names: `all_cpu_usage_box.pdf`, `all_ram_usage_box.pdf`, and `dw_page_fetch_time_box_plot.pdf`.

#### Using our experimental data

Our experimental data is located in `evaluation/scalability/scalabilityResults.zip`. To re-evaluate using our data, first extract the contents of the zip file, and then run the following file to re-produce the plots.

```bash
python3 plot_stress_onefile_multi.py
```

Upon completion, this script will generate the graphs seen in Fig. 7 under the names: `all_cpu_usage_box.pdf`, `all_ram_usage_box.pdf`, and `dw_page_fetch_time_box_plot.pdf`.

<!-- #### A. Recollecting the scalability data (Manual Procedure)

To re-collect the experiment data, the reviewer must first set up the SP and DW on a rented server. Follow **Section 3. Running the SP and DW on separate servers** for info on how to do this.

After this is done, the experiment is almost ready to be re-run. This experiment includes running a large number of clients, so either a single heavy-duty machine or several smaller ones will be needed to run the test. The more machines that are used to run the tests, the more time it's going to take to re-collect the data for the final processing. In our examples, we will assume two machines are used for the client.

**IMPORTANT NOTE**: Since this test will not be using Docker to run the clients, keep in mind that the environment variable for the `DW_ADDRESS` should be manually set to the address of the `DW` that was rented by the reviewer before running the clients. This can be done in one of three ways:

1. (easiest) Manually changing the `DW_ADDRESS` variable value at the top of the `client/client.py` file.
2. Using the ENV command before running the client commands.
3. Putting the environment variable in your terminal startup script, so it's persistent.

There is also a telemetry command that shall be run on both the SP and DW machines prior to each test, which will monitor the CPU and RAM usage of the system while the code runs.

To run an instance of the test, 4 commands shall be run:

* ***(1 & 2)*** The telemetry command on the DW and SP: To run this command, navigate to the root directory of the repository on each of the corresponding servers. Then run the following command, where `<total_number_of_clients>` is the number of clients that will be stress testing the system (more on this later on):

```bash
python3 telemetry.py <total_number_of_clients>
```

* ***(3)*** Running the first half of the clients on the first client machine: To run clients from a machine, navigate to the `client` folder. Then run the following command, where `<total_number_of_clients>` is the number of clients that will be stress testing the system, `<number_of_clients_on_this_machine>` is the number of clients that are going to be run on the first machine, and `start_from` is where this machine shall start (i.e., if this is the first machine, `<start_from>` shall be 0, and if it's second one, it should be `<total_number_of_clients> - <number_of_clients_on_this_machine>`):

```bash
bash <total_number_of_clients> <number_of_clients_on_this_machine> <start_from>
```

* ***(4)*** Running the second half of the clients on the second client machine, similar to the instructions given above.

These steps have to be repeated for the total number of clients, starting with 1, and going up to 256 by powers of 2. Here's the full list that needs to be run: [1,2,4,8,16,32,64,128,256]. We strongly recommend using more than one client machine for the 128 and 256 tests.

After all the tests are fully run, you have to collect the following folders from the machines and copy them to the `client` folder of the repository in the machine you will be using to plot the figures:

1. the `telemetry_results` folder from both the DW and SP machines. These folders should be renamed to `decoy_results` and `shade_results` for the DW and SP, respectively. You can replace these folders in place of the ones already provided to you.
2. The `preparation_results` folder should be collected from each client machine. For the tests that were on more than one machine (e.g., 128 and 256 clients), you will have two files with varying "start_from" values in their names. You can simply copy the contents of one of these files into the other and delete the first one. After doing so, rename the file so that it matches the files that were run on a single machine (i.e., `client_times_{<total_number_of_clients>}.csv`). -->

#### B. Analyzing the data and plotting the plots

To plot the figures seen in the paper (Fig. 7), you can navigate to the `client` directory, and then either use the `plot_stress_test.ipynb` notebook, or the all-in-one file provided, similar to previous sections. This notebook will use the data in the `decoy_results`, `shade_results`, and `preparation_results` folders to plot the figures seen in the paper. To run the experiment, run the following command:

```bash
python3 plot_stress_onefile.py
```

## 3. Running the SP and DW on separate servers

After renting the machines for the DW and SP, SSH into them and navigate to the corresponding folder (`decoywebsite` for the DW, and `shadeproxy` for the SP), and run the following command to build the Docker image.

```bash
docker build -t <image_name> -f <Dockerfile_name> .
```

Then, for each of the components, use the corresponding command below to run the component (always run the client last).

* For the decoy website, run the following, where `<address_for_SP>` is the IP address for the SP server, starting with http, and ending with the SP port: "`http://123.456.789.123:8001`", and `<decoywebsite_image>` is the name you used to build the decoy website image in the step above.

```bash
docker run -d --name redis-container  -p 6379:6379 redis

docker run -d -e SP_ADDRESS=<address_for_SP> --name decoywebsite_container  -p 8000:8000 <decoywebsite_image> 
```

* For the shade proxy, run the following, where `<address_for_DW>` is the IP address for the DW server, starting with http, and ending with the DW port: "`http://123.456.789.123:8000`", and `<shadeproxy_image>` is the name you used to build the shade proxy image in the step above.

```bash
docker run -d -e DW_ADDRESS=<address_for_DW> --name shadeproxy_container  -p 8001:8001 <shadeproxy_image> 
```

## 4. Running the tests using our setup

Here is the info for the VMs we've set up, and how to use them:

### decoy-website

The IP and username for this VM is: `root@24.199.102.212`. After ssh-ing into the machine, you can get ready to run the tests by running:

```bash
. readyme.sh
```

Then, for running the decoy-website, run: `make reset-run`. This command makes sure that all residue from past tests has been cleaned up before running the decoy-website again. To stop the system, simply press `CTRL + C`.

### shade-proxy

The IP and username for this VM is: `root@143.198.78.172`. After ssh-ing into the machine, you can get ready to run the tests by running:

```bash
. readyme.sh
```

Then, for running the shade-proxy, run: `python3 shadeproxy.py`.

### client-india

The IP and username for this VM is: `root@167.71.228.168`. After ssh-ing into the machine, you can get ready to run the tests by running:

```bash
. readyme.sh
```

Then, after making sure that the DW and SP are running, you can use `python3 client.py` to run a quick test on the client. This will run the same test code that runs when using docker compose up. You can use it as a sanity check to make sure everything is alright. Then, for running the experiments, proceed as mentioned in the text above.

### Target Website

Our target website is running under `http://159.203.11.161`.

**Important note: Always stop the DW and SP processes in between experiments/runs, as residue from one test/run might affect others.**