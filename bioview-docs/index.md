# BioView

BioView is a research tool focused at biomedical researchers for accurate data acquisition aimed at being GUI-first and provide high throughput with a low overhead. BioView is designed to be [easily extensible](architecture/adding-a-backend.md) while providing guarantees on [data integrity](guarantees/integrity.md), [synchronicity](guarantees/synchronicity.md), and [safety](guarantees/safety.md).

Currently, BioView works with the following hardware acquisition systems *(additional systems will be implemented as need arises or you may submit your own implementations by [raising a pull request](contributing/contribution-guidelines.md))* -

- Ettus Universal Software Radio Peripheral (USRP) devices
- BIOPAC MP Series of Devices
- Microphones/Speakers using OS-specific APIs

Now that you're here, you might want to check out on [how to install BioView](installation.md) for your research or maybe [how to run your first experiment](guide/getting-started.md#your-first-recording)! Whatever it is that you are looking for, we hope you find it here... and if not, please [let us know](contributing/reporting.md) so that we may improve these docs.

### Legal Stuff 

> If I have seen further than others, it is only because I was standing on the shoulders of giants - Isaac Newton

We believe in an open Internet with a free flow of knowledge, which is why BioView is distributed under the [GNU General Public License v3](home/license.md). The software is provided as-is, without any warranties, but also without any restrictions so feel free to make your own modifications without concern *(just, you know, share them back to the public domain)*.
