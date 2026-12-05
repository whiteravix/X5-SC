# XG5 — Persian (fa) translation of the app UI

Every visible word of the app's own interface, with the Persian wording proposed for it.
Game titles are **not** translated: they stay exactly as the store lists them, as the app's own
language screen already promises ("Game titles and descriptions stay as the store lists them.").

The Persian text draws with the font the app already ships for Arabic and Urdu: the console's
Noto Sans Arabic covers the whole Arabic block, Persian letters (پ چ ژ گ ی ک) included, and HarfBuzz
shapes Persian with it correctly. No new font is needed.

Numbers stay Western (0-9), like every other locale in the app.

## Browse / the home screen

| key | English | Persian |
| --- | --- | --- |
| `browse.addToFavorites` | Add to favorites | افزودن به علاقه‌مندی‌ها |
| `browse.continueDownloading` | Continue downloading | ادامهٔ دانلود |
| `browse.continueFailed` | Failed · open to retry | ناموفق · برای تلاش دوباره باز کنید |
| `browse.favorited` | Favorite | علاقه‌مندی |
| `browse.folderInstall` | Folder installs will stop getting updates soon. Install the single-file version by hand | نصب از پوشه به‌زودی به‌روزرسانی نمی‌شود. نسخهٔ تک‌فایلی را دستی نصب کنید |
| `browse.footer` | Spectrum Library | کتابخانهٔ اسپکتروم |
| `browse.popularGenres` | Popular genres | ژانرهای محبوب |
| `browse.popularNow` | Popular now | محبوب‌های این روزها |
| `browse.recentlyViewed` | Recently viewed | دیده‌شده‌های اخیر |
| `browse.reviews` | {count} reviews | {count} نقد |
| `browse.viewGame` | View game | دیدن بازی |

## Vikingfile capture

| key | English | Persian |
| --- | --- | --- |
| `capture.capturing` | Complete verification and select Download | تأیید را کامل کنید و «دانلود» را بزنید |
| `capture.detail` | Return here after selecting Download. Your download starts automatically when the file is verified. Capture lasts up to 3 minutes. | پس از زدن «دانلود» به اینجا برگردید. دانلود شما وقتی فایل تأیید شد خودکار آغاز می‌شود. این مرحله حداکثر 3 دقیقه طول می‌کشد. |
| `capture.preparing` | Preparing the file verification… | آماده‌سازی تأیید فایل… |
| `capture.title` | Vikingfile verification | تأیید Vikingfile |
| `capture.validating` | Checking the captured file… | بررسی فایل دریافت‌شده… |

## Library and search

| key | English | Persian |
| --- | --- | --- |
| `catalog.empty.browseAll` | Browse the full library | مرور کل کتابخانه |
| `catalog.empty.filtersHint` | Remove a filter above, or open Filters to change them. | یکی از فیلترهای بالا را بردارید، یا برای تغییرشان «فیلترها» را باز کنید. |
| `catalog.empty.filtersTitle` | No games match these filters | هیچ بازی‌ای با این فیلترها پیدا نشد |
| `catalog.empty.queryHint` | Check the spelling, remove a filter or try another title. | املا را بررسی کنید، فیلتری را بردارید یا عنوان دیگری را امتحان کنید. |
| `catalog.empty.queryTitle` | Nothing found for “{query}” | چیزی برای «{query}» پیدا نشد |
| `catalog.empty.wishlistHint` | Open a game and choose “Add to favorites” to keep it here. | یک بازی را باز کنید و «افزودن به علاقه‌مندی‌ها» را بزنید تا اینجا بماند. |
| `catalog.empty.wishlistTitle` | No favorites yet | هنوز علاقه‌مندی ندارید |
| `catalog.favorites` | Your favorites | علاقه‌مندی‌های شما |
| `catalog.gameCount` | {count, plural, one {# game} other {# games}} | {count, plural, one {# بازی} other {# بازی}} |
| `catalog.library` | Browse library | مرور کتابخانه |
| `catalog.resultsFor` | Results for “{query}” | نتیجه‌ها برای «{query}» |
| `catalog.start.hint` | The console needs the internet to fetch the library. A Retry tries again; a power cycle also clears it. | کنسول برای گرفتن کتابخانه به اینترنت نیاز دارد. «تلاش دوباره» دوباره می‌کشد؛ خاموش و روشن کردن کنسول هم مشکل را برطرف می‌کند. |
| `catalog.start.retry` | Retry | تلاش دوباره |
| `catalog.start.title` | The game library could not load | کتابخانهٔ بازی‌ها بارگذاری نشد |

## Shared

| key | English | Persian |
| --- | --- | --- |
| `common.seeAll` | See all | دیدن همه |

## The download button and its options

| key | English | Persian |
| --- | --- | --- |
| `download.browser.action` | Open it, pass its check, then enter the file link below. | آن را باز کنید، بررسی‌اش را بگذرانید و بعد نشانی فایل را در پایین وارد کنید. |
| `download.browser.partTitle` | Part {part} of {parts} needs its host's page | قسمت {part} از {parts} به صفحهٔ میزبانش نیاز دارد |
| `download.browser.title` | This host needs its web page first | این میزبان اول به صفحهٔ وبش نیاز دارد |
| `download.button.awaiting-browser` | Open host page | باز کردن صفحهٔ میزبان |
| `download.button.downloaded` | Scan with ShadowMount | اسکن با ShadowMount |
| `download.button.extracted` | Files extracted | فایل‌ها استخراج شد |
| `download.button.extracting` | Extracting | در حال استخراج |
| `download.button.extraction-required` | Archive downloaded | آرشیو دانلود شد |
| `download.button.failed` | Retry | تلاش دوباره |
| `download.button.file-downloaded` | File downloaded | فایل دانلود شد |
| `download.button.finishing` | Finishing up | در حال پایان کار |
| `download.button.idle` | Download | دانلود |
| `download.button.installed` | Installed | نصب شد |
| `download.button.installer-required` | Install PKG | نصب PKG |
| `download.button.installing` | Installing | در حال نصب |
| `download.button.no-space` | Not enough space | فضای کافی نیست |
| `download.button.pause` | Pause | مکث |
| `download.button.paused` | Resume | ادامه |
| `download.button.pausing` | Pausing | در حال مکث |
| `download.button.queued` | Pause queued download | مکث دانلود در صف |
| `download.button.removing` | Deleting files | در حال حذف فایل‌ها |
| `download.button.stale` | Restart download | شروع دوبارهٔ دانلود |
| `download.button.unavailable` | No download source | منبع دانلودی وجود ندارد |
| `download.button.verifying` | Verifying | در حال تأیید |
| `download.enterLink` | Enter file link | وارد کردن نشانی فایل |
| `download.enterPartLink` | Enter file link for part {part} of {parts} | نشانی فایل قسمت {part} از {parts} را وارد کنید |
| `download.fileLink` | File link | نشانی فایل |
| `download.fileLinkDetail` | Type the link of the file itself, the one that starts the download after the host's check, not the page address. | نشانی خودِ فایل را بنویسید، همان که پس از بررسی میزبان دانلود را آغاز می‌کند، نه نشانی صفحه. |
| `download.free` | {size} free | {size} آزاد |
| `download.moreOptions` | More options | گزینه‌های بیشتر |
| `download.noFit` | Doesn't fit on this drive | روی این درایو جا نمی‌شود |
| `download.openQueue` | Open Downloads | باز کردن دانلودها |
| `download.optionsTitle` | Download options | گزینه‌های دانلود |
| `download.otherSource.detail` | Pick a different host or version. | میزبان یا نسخهٔ دیگری انتخاب کنید. |
| `download.otherSource.label` | Choose another source | انتخاب منبع دیگر |
| `download.partFileLink` | Part {part} of {parts}: file link | قسمت {part} از {parts}: نشانی فایل |
| `download.remove.detail` | Stops it and leaves any downloaded file on the drive. | متوقفش می‌کند و فایل دانلودشده روی درایو می‌ماند. |
| `download.remove.label` | Remove from queue | حذف از صف |
| `download.restart.detail` | Starts the download over. | دانلود را از نو آغاز می‌کند. |
| `download.restart.detailSaved` | Deletes the {size} downloaded so far and starts over. | {size} دانلودشده تا اینجا را پاک و از نو آغاز می‌کند. |
| `download.restart.label` | Restart from zero | شروع دوباره از صفر |
| `download.saveTo` | Save to {drive} | ذخیره در {drive} |
| `download.soFar` | {size} so far | {size} تا اینجا |
| `download.source` | Source: {source} | منبع: {source} |
| `download.space.free` | Free {size} on {drive}, then try again. | {size} روی {drive} آزاد کنید و دوباره تلاش کنید. |
| `download.space.otherDrive` | {drive} has {size} free: choose it under Save to. | {drive}، {size} فضای آزاد دارد: آن را در «ذخیره در» انتخاب کنید. |
| `download.status.awaitingLink` | Waiting for a file link | در انتظار نشانی فایل |
| `download.status.needs` | Needs {size} | {size} لازم دارد |
| `download.status.noSpace` | Does not fit on this drive | روی این درایو جا نمی‌شود |
| `download.status.progress` | {done} of {total} | {done} از {total} |
| `download.status.ready` | Ready to download | آمادهٔ دانلود |
| `download.status.unavailable` | This catalog entry has no file URL | این ورودی کاتالوگ نشانی فایل ندارد |

## Download state (the status line)

| key | English | Persian |
| --- | --- | --- |
| `downloadState.awaiting-browser` | Waiting for browser verification | در انتظار تأیید مرورگر |
| `downloadState.connecting` | Connecting… | در حال اتصال… |
| `downloadState.downloaded` | Ready to install | آمادهٔ نصب |
| `downloadState.downloading` | Downloading | در حال دانلود |
| `downloadState.extracted` | Files extracted | فایل‌ها استخراج شد |
| `downloadState.extracting` | Extracting downloaded files… | در حال استخراج فایل‌های دانلودشده… |
| `downloadState.extraction-required` | Downloaded; extract the archive | دانلود شد؛ آرشیو را استخراج کنید |
| `downloadState.failed` | Failed | ناموفق |
| `downloadState.file-downloaded` | File downloaded; inspect its format | فایل دانلود شد؛ قالبش را بررسی کنید |
| `downloadState.finishing` | Finishing up… | در حال پایان کار… |
| `downloadState.installed` | Installed | نصب شد |
| `downloadState.installer-required` | Downloaded; ready to install | دانلود شد؛ آمادهٔ نصب است |
| `downloadState.installing` | Installing | در حال نصب |
| `downloadState.paused` | Paused | متوقف |
| `downloadState.pausing` | Pausing… | در حال مکث… |
| `downloadState.queued` | Queued | در صف |
| `downloadState.removing` | Deleting files… | در حال حذف فایل‌ها… |
| `downloadState.resolving` | Connecting… | در حال اتصال… |
| `downloadState.verifying` | Checking file hashes… | در حال بررسی هش فایل… |

## The Downloads screen

| key | English | Persian |
| --- | --- | --- |
| `downloads.action.continueOnPage` | Continue on game page | ادامه در صفحهٔ بازی |
| `downloads.action.gamePage` | Game page | صفحهٔ بازی |
| `downloads.action.install` | Install | نصب |
| `downloads.action.pause` | Pause | مکث |
| `downloads.action.pausing` | Pausing | در حال مکث |
| `downloads.action.restart` | Restart | شروع دوباره |
| `downloads.action.resume` | Resume | ادامه |
| `downloads.action.retry` | Retry | تلاش دوباره |
| `downloads.afterVerification` | After verification, return here and enter the final file URL. | پس از تأیید، به اینجا برگردید و نشانی نهایی فایل را وارد کنید. |
| `downloads.archiveNotDeleted` | The downloaded archive could not be deleted: {error} | آرشیو دانلودشده حذف نشد: {error} |
| `downloads.browseGames` | Browse games | مرور بازی‌ها |
| `downloads.empty` | No downloads | دانلودی نیست |
| `downloads.emptyDetail` | Games you download appear here with their progress. | بازی‌هایی که دانلود می‌کنید با پیشرفتشان اینجا ظاهر می‌شوند. |
| `downloads.extractedReady` | {parts, select, all {All parts} other {Archive}} verified and extracted. Ready to install. | {parts, select, all {همهٔ قسمت‌ها} other {آرشیو}} تأیید و استخراج شد. آمادهٔ نصب است. |
| `downloads.extractedTo` | Extracted to {path} | در {path} استخراج شد |
| `downloads.installFailed` | The console refused the package. Press Install to try again. | کنسول بسته را نپذیرفت. برای تلاش دوباره «نصب» را بزنید. |
| `downloads.installHint` | Close XG5 to finish: ShadowMount installs once no game is open. | برای پایان، XG5 را ببندید: ShadowMount وقتی هیچ بازی‌ای باز نباشد نصب می‌کند. |
| `downloads.installRequested` | Install requested. Close XG5 to finish: ShadowMount installs once no game is open. | درخواست نصب ثبت شد. برای پایان، XG5 را ببندید: ShadowMount وقتی هیچ بازی‌ای باز نباشد نصب می‌کند. |
| `downloads.installed` | Installed. It's on the home screen. | نصب شد. روی صفحهٔ خانه است. |
| `downloads.notice.captured` | Link captured, return to XG5 | نشانی گرفته شد، به XG5 برگردید |
| `downloads.notice.complete` | Download complete | دانلود کامل شد |
| `downloads.notice.failed` | Download failed | دانلود ناموفق بود |
| `downloads.notice.installed` | Game installed | بازی نصب شد |
| `downloads.packagesExtracted` | Packages extracted to {path}. A PKG installer is required. | بسته‌ها در {path} استخراج شدند. نصب‌کنندهٔ PKG لازم است. |
| `downloads.panel.activity` | ACTIVITY | فعالیت |
| `downloads.panel.average` | Average | میانگین |
| `downloads.panel.awake` | The console stays awake until downloads finish. | کنسول تا پایان دانلودها بیدار می‌ماند. |
| `downloads.panel.connections` | Connections | اتصال‌ها |
| `downloads.panel.downloading` | Downloading | در حال دانلود |
| `downloads.panel.idle` | Idle | بیکار |
| `downloads.panel.installNote` | Finished games install through ShadowMount, which waits until no game is open. Close XG5 to let it finish. | بازی‌های تمام‌شده را ShadowMount نصب می‌کند؛ تا وقتی هیچ بازی‌ای باز نباشد صبر می‌کند. برای تمام شدن، XG5 را ببندید. |
| `downloads.panel.installing` | INSTALLING | در حال نصب |
| `downloads.panel.low` | Low | کم |
| `downloads.panel.none` | None | هیچ |
| `downloads.panel.peak` | Peak | بیشینه |
| `downloads.panel.storage` | STORAGE | ذخیره‌سازی |
| `downloads.panel.timeLeft` | Time left | زمان باقی‌مانده |
| `downloads.panel.unavailable` | Unavailable | در دسترس نیست |
| `downloads.panel.used` | {used} of {total} used | {used} از {total} مصرف شده |
| `downloads.part` | Part {part} of {parts} | قسمت {part} از {parts} |
| `downloads.problem` | {title}. {action} | {title}. {action} |
| `downloads.section.active` | ACTIVE | در جریان |
| `downloads.section.completed` | COMPLETED | تمام‌شده |
| `downloads.section.stopped` | STOPPED | متوقف‌شده |
| `downloads.stats.download` | Download | دانلود |
| `downloads.stats.write` | Write | نوشتن |
| `downloads.summary.completed` | {count} completed | {count} تمام‌شده |
| `downloads.summary.failed` | {count} failed | {count} ناموفق |
| `downloads.summary.inProgress` | {count} in progress | {count} در جریان |
| `downloads.summary.paused` | {count} paused | {count} متوقف |
| `downloads.switchedSource` | {failed} didn't work, so XG5 switched to {next}. | {failed} کار نکرد، پس XG5 به {next} تغییر کرد. |
| `downloads.timeLeft` | {time} left | {time} باقی‌مانده |
| `downloads.title` | Downloads | دانلودها |
| `downloads.unavailable` | Downloads are unavailable | دانلودها در دسترس نیستند |
| `downloads.writingToDisk` | Writing to disk… | در حال نوشتن روی دیسک… |

## Drives

| key | English | Persian |
| --- | --- | --- |
| `drives.extended` | Extended storage {number} | حافظهٔ توسعه‌یافته {number} |
| `drives.internal` | Internal storage | حافظهٔ داخلی |
| `drives.thisDevice` | This device | این دستگاه |
| `drives.usb` | USB drive {number} | درایو USB شمارهٔ {number} |

## Errors and what to do about them

| key | English | Persian |
| --- | --- | --- |
| `errors.action.checkConnection` | Check the console's internet connection, then Retry. | اتصال اینترنت کنسول را بررسی و سپس «تلاش دوباره» کنید. |
| `errors.action.freeOrOtherDrive` | Free space, or choose another drive under Save to. | فضا آزاد کنید، یا درایو دیگری را در «ذخیره در» انتخاب کنید. |
| `errors.action.freeThenResume` | Free space on the drive, then Resume. | روی درایو فضا آزاد و سپس «ادامه» کنید. |
| `errors.action.freeThenRetry` | Free space on the drive, then Retry, or cancel and save elsewhere. | روی درایو فضا آزاد و سپس «تلاش دوباره» کنید، یا لغو و جای دیگری ذخیره کنید. |
| `errors.action.openSource` | Open the source, then enter its final file URL. | منبع را باز کنید و سپس نشانی نهایی فایل را وارد کنید. |
| `errors.action.otherSource` | Cancel it and pick another source. | لغو کنید و منبع دیگری انتخاب کنید. |
| `errors.action.reconnect` | Reconnect the original drive, then Resume. | درایو اصلی را دوباره وصل و سپس «ادامه» کنید. |
| `errors.action.reopenApp` | Close and reopen XG5, then Retry. | XG5 را ببندید و دوباره باز کنید، سپس «تلاش دوباره» کنید. |
| `errors.action.restart` | Restart to download it again. | برای دانلود دوباره، شروع دوباره کنید. |
| `errors.action.restartFromZero` | Restart it from zero. | آن را از صفر شروع دوباره کنید. |
| `errors.action.resume` | Resume to continue. | برای ادامه، «ادامه» را بزنید. |
| `errors.action.retryLater` | Retry in a few minutes. | چند دقیقه دیگر تلاش دوباره کنید. |
| `errors.action.retryOrOtherSource` | Retry, or pick another source. | تلاش دوباره، یا انتخاب منبع دیگر. |
| `errors.action.retryPart` | Retry to download that part again. | برای دانلود دوبارهٔ آن قسمت، تلاش دوباره کنید. |
| `errors.archivePassword` | The archive's password doesn't work | گذرواژهٔ آرشیو کار نمی‌کند |
| `errors.archiveTooLarge` | This archive can't be extracted on the console | این آرشیو روی کنسول قابل استخراج نیست |
| `errors.damaged` | The file arrived damaged | فایل آسیب‌دیده رسید |
| `errors.driveDisconnected` | Drive disconnected | درایو قطع شد |
| `errors.fileChanged` | The file changed on the server | فایل روی سرور تغییر کرده است |
| `errors.interrupted` | Stopped when the app closed | هنگام بستن برنامه متوقف شد |
| `errors.linkGone` | Download link no longer works | نشانی دانلود دیگر کار نمی‌کند |
| `errors.missingParts` | This source is missing parts | این منبع ناقص است |
| `errors.needsBrowser` | This source needs a web browser | این منبع به مرورگر نیاز دارد |
| `errors.noConnection` | No connection to the server | اتصال به سرور برقرار نشد |
| `errors.noMemory` | Not enough memory to extract | حافظهٔ کافی برای استخراج نیست |
| `errors.noSpace` | Not enough free space | فضای آزاد کافی نیست |
| `errors.noSpaceOn` | Not enough space on {root}: needs {need}, {free} free{queued, select, yes { after queued downloads} other {}} | فضای کافی روی {root} نیست: {need} لازم است، {free} آزاد{queued, select, yes { پس از دانلودهای در صف} other {}} |
| `errors.partIncomplete` | Part {part} looks incomplete | قسمت {part} ناقص به نظر می‌رسد |
| `errors.partialDeleted` | Its downloaded files were deleted | فایل‌های دانلودشده‌اش حذف شدند |
| `errors.serverBusy` | Server is busy | سرور شلوغ است |
| `errors.staleProgress` | Saved progress can't be resumed | پیشرفت ذخیره‌شده قابل ادامه نیست |

## Feature chips

| key | English | Persian |
| --- | --- | --- |
| `feature.cloudSaves` | Cloud saves | ذخیرهٔ ابری |
| `feature.coOp` | Co-op | همکاری |
| `feature.crossPlay` | Cross-play | بازی بین‌دستگاهی |
| `feature.dualsenseFeatures` | DualSense features | قابلیت‌های DualSense |
| `feature.onlineMultiplayer` | Online multiplayer | چندنفرهٔ آنلاین |
| `feature.singlePlayer` | Single-player | تک‌نفره |

## The Files screen

| key | English | Persian |
| --- | --- | --- |
| `files.byShadowMount` | ShadowMount installs it | ShadowMount نصبش می‌کند |
| `files.confirmDelete` | Press again to delete · {size} | برای حذف دوباره بزنید · {size} |
| `files.deleteFailed` | This file couldn't be deleted. Try again. | این فایل حذف نشد. دوباره تلاش کنید. |
| `files.deleted` | Deleted {name} | {name} حذف شد |
| `files.drives` | Drives | درایوها |
| `files.empty` | Nothing here yet | هنوز چیزی اینجا نیست |
| `files.emptyDetail` | Downloads land in these folders, and files you copy over FTP show up too. | دانلودها در این پوشه‌ها می‌نشینند و فایل‌هایی که با FTP کپی می‌کنید هم اینجا دیده می‌شوند. |
| `files.free` | {free} free of {total} | {free} آزاد از {total} |
| `files.installDone` | Installed. It's on the home screen. | نصب شد. روی صفحهٔ خانه است. |
| `files.installFailed` | The console refused this package. Check that kstuff is loaded, then try again. | کنسول این بسته را نپذیرفت. مطمئن شوید kstuff بارگذاری شده، سپس دوباره تلاش کنید. |
| `files.installed` | Installed | نصب شد |
| `files.installing` | Installing · {percent} | در حال نصب · {percent} |
| `files.kind.all` | All files | همهٔ فایل‌ها |
| `files.kind.archives` | Archives | آرشیوها |
| `files.kind.extracted` | Extracted | استخراج‌شده‌ها |
| `files.kind.images` | Game images | ایمیج بازی‌ها |
| `files.kind.other` | Other files | سایر فایل‌ها |
| `files.kind.packages` | Packages | بسته‌ها |
| `files.kinds` | Show | نمایش |
| `files.notInstalled` | Not installed | نصب نشده |
| `files.otherData` | Games and system | بازی‌ها و سیستم |
| `files.shadowMountOff` | ShadowMount isn't running | ShadowMount اجرا نمی‌شود |
| `files.shadowMountOn` | ShadowMount is running | ShadowMount در حال اجراست |
| `files.summary` | {count, plural, one {# file} other {# files}} · {size} | {count, plural, one {# فایل} other {# فایل}} · {size} |
| `files.title` | Files | فایل‌ها |
| `files.type.archive` | Archive | آرشیو |
| `files.type.file` | File | فایل |
| `files.type.folder` | Folder | پوشه |
| `files.type.image` | Game image | ایمیج بازی |
| `files.type.package` | PKG | PKG |
| `files.waitingShadowMount` | Waits for ShadowMount | منتظر ShadowMount می‌ماند |

## Filters

| key | English | Persian |
| --- | --- | --- |
| `filters.access.direct` | Direct download | دانلود مستقیم |
| `filters.clearAll` | Clear all | پاک کردن همه |
| `filters.clearFacet` | Clear | پاک کردن |
| `filters.facet.access` | Download | دانلود |
| `filters.facet.feature` | Features | قابلیت‌ها |
| `filters.facet.genre` | Genre | ژانر |
| `filters.facet.platform` | Platform | پلتفرم |
| `filters.facet.provider` | Download host | میزبان دانلود |
| `filters.facet.release` | Release | تاریخ انتشار |
| `filters.facet.size` | Size | حجم |
| `filters.favorites` | Favorites | علاقه‌مندی‌ها |
| `filters.more` | +{count} more | +{count} بیشتر |
| `filters.queryChip` | “{query}” | «{query}» |
| `filters.release.current` | 2020–2023 | 2020–2023 |
| `filters.release.older` | Before 2020 | پیش از 2020 |
| `filters.release.recent` | Since 2024 | از 2024 به بعد |
| `filters.selected` | {count} selected | {count} انتخاب‌شده |
| `filters.show` | Show {count, plural, one {# game} other {# games}} | نمایش {count, plural, one {# بازی} other {# بازی}} |
| `filters.size.large` | Over 50 GB | بیش از 50 GB |
| `filters.size.medium` | 10–50 GB | 10–50 GB |
| `filters.size.small` | Under 10 GB | کمتر از 10 GB |
| `filters.title` | Filters | فیلترها |

## Game page

| key | English | Persian |
| --- | --- | --- |
| `game.about` | About this game | دربارهٔ این بازی |
| `game.addToFavorites` | Add to favorites | افزودن به علاقه‌مندی‌ها |
| `game.back.browse` | Library | کتابخانه |
| `game.back.downloads` | Downloads | دانلودها |
| `game.back.search` | Search | جست‌وجو |
| `game.details` | Details | جزئیات |
| `game.facts.downloadSize` | Download size | حجم دانلود |
| `game.facts.installSize` | Install size | حجم نصب |
| `game.facts.platform` | Platform | پلتفرم |
| `game.facts.publisher` | Publisher | ناشر |
| `game.facts.releaseDate` | Release date | تاریخ انتشار |
| `game.favorite` | Favorite | علاقه‌مندی |
| `game.features` | Features | قابلیت‌ها |
| `game.metacritic` | Metacritic | متاکریتیک |
| `game.moreLikeThis` | More like this | شبیه به این |
| `game.released` | Released {year} | منتشر شده در {year} |
| `game.shotPosition` | {index} / {total} | {index} / {total} |
| `game.showLess` | Show less | کمتر نشان بده |
| `game.showMore` | Show more | بیشتر نشان بده |

## Genres

| key | English | Persian |
| --- | --- | --- |
| `genre.action` | Action | اکشن |
| `genre.adventure` | Adventure | ماجراجویی |
| `genre.arcade` | Arcade | آرکید |
| `genre.boardGame` | Board Game | بازی رومیزی |
| `genre.brainTraining` | Brain Training | تمرین مغز |
| `genre.casual` | Casual | تفریحی |
| `genre.educational` | Educational | آموزشی |
| `genre.family` | Family | خانوادگی |
| `genre.fighting` | Fighting | مبارزه‌ای |
| `genre.horror` | Horror | ترسناک |
| `genre.indie` | Indie | مستقل |
| `genre.musicRhythm` | Music/Rhythm | موسیقی/ریتم |
| `genre.party` | Party | مهمانی |
| `genre.puzzle` | Puzzle | پازل |
| `genre.quiz` | Quiz | کوییز |
| `genre.racing` | Racing | مسابقه‌ای |
| `genre.rpg` | RPG | RPG |
| `genre.shooter` | Shooter | تیراندازی |
| `genre.simulation` | Simulation | شبیه‌سازی |
| `genre.sport` | Sport | ورزشی |
| `genre.sports` | Sports | ورزشی |
| `genre.strategy` | Strategy | استراتژی |

## Controller button hints

| key | English | Persian |
| --- | --- | --- |
| `hints.back` | Back | بازگشت |
| `hints.clear` | Clear | پاک کردن |
| `hints.close` | Close | بستن |
| `hints.confirm` | Confirm | تأیید |
| `hints.confirmDelete` | Delete for good | حذف کامل |
| `hints.delete` | Delete | حذف |
| `hints.favorite` | Favorite | علاقه‌مندی |
| `hints.filters` | Filters | فیلترها |
| `hints.gamePage` | Game page | صفحهٔ بازی |
| `hints.install` | Install | نصب |
| `hints.pauseResume` | Pause / Resume | مکث / ادامه |
| `hints.previousNext` | Previous / Next | قبلی / بعدی |
| `hints.remove` | Remove | حذف |
| `hints.search` | Search | جست‌وجو |
| `hints.sections` | Sections | بخش‌ها |
| `hints.select` | Select | انتخاب |
| `hints.space` | Space | فضا |
| `hints.toggle` | Toggle | تغییر وضعیت |
| `hints.top` | Top | بالا |
| `hints.type` | Type | نوع |
| `hints.view` | View | دیدن |

## Install

| key | English | Persian |
| --- | --- | --- |
| `install.added` | Added to downloads | به دانلودها افزوده شد |
| `install.complete` | Download complete | دانلود کامل شد |
| `install.manage` | Manage it in Downloads | در «دانلودها» مدیریتش کنید |

## On-screen keyboard

| key | English | Persian |
| --- | --- | --- |
| `keyboard.clear` | Clear | پاک کردن |
| `keyboard.delete` | Delete | حذف |
| `keyboard.done` | Done | انجام شد |
| `keyboard.lowercase` | Lowercase | حروف کوچک |
| `keyboard.space` | Space | فاصله |
| `keyboard.uppercase` | Uppercase | حروف بزرگ |

## Language picker

| key | English | Persian |
| --- | --- | --- |
| `language.name.ar` | Arabic | عربی |
| `language.name.bn` | Bengali | بنگالی |
| `language.name.de` | German | آلمانی |
| `language.name.en` | English | انگلیسی |
| `language.name.es` | Spanish | اسپانیایی |
| `language.name.fr` | French | فرانسوی |
| `language.name.hi` | Hindi | هندی |
| `language.name.id` | Indonesian | اندونزیایی |
| `language.name.ja` | Japanese | ژاپنی |
| `language.name.pt-BR` | Portuguese (Brazil) | پرتغالی (برزیل) |
| `language.name.ru` | Russian | روسی |
| `language.name.ur` | Urdu | اردو |
| `language.name.zh-Hans` | Chinese (Simplified) | چینی (ساده‌شده) |
| `language.subtitle` | Game titles and descriptions stay as the store lists them. | عنوان بازی‌ها و توضیحات همان‌طور که فروشگاه فهرست کرده باقی می‌مانند. |
| `language.system` | System language | زبان سیستم |
| `language.title` | Language | زبان |

## Main navigation

| key | English | Persian |
| --- | --- | --- |
| `nav.allGames` | All games | همهٔ بازی‌ها |
| `nav.browse` | Browse | مرور |
| `nav.discover` | Discover | کشف |
| `nav.files` | Files | فایل‌ها |
| `nav.new` | New releases | انتشارهای جدید |
| `nav.search` | Search | جست‌وجو |
| `nav.top` | Top rated | برترین‌ها |

## Search

| key | English | Persian |
| --- | --- | --- |
| `search.noMatch` | No games match “{query}” | هیچ بازی‌ای با «{query}» پیدا نشد |
| `search.placeholder` | Search library | جست‌وجو در کتابخانه |
| `search.popular` | Popular | محبوب |
| `search.recent` | Recent searches | جست‌وجوهای اخیر |
| `search.resultsFor` | Results for “{query}” | نتیجه‌ها برای «{query}» |
| `search.tryGenre` | Check the spelling, or try a genre: | املا را بررسی کنید یا یک ژانر را امتحان کنید: |

## ShadowMount

| key | English | Persian |
| --- | --- | --- |
| `shadowMount.offAction` | The game shows up once you load it. Add it to your jailbreak's autoload to keep it on. | بازی پس از بارگذاری ظاهر می‌شود. برای ماندن، آن را به autoload جیل‌بریک خود اضافه کنید. |
| `shadowMount.offTitle` | ShadowMount isn't running | ShadowMount اجرا نمی‌شود |

## Sorting

| key | English | Persian |
| --- | --- | --- |
| `sort.label` | Sort | مرتب‌سازی |
| `sort.newest` | New releases | انتشارهای جدید |
| `sort.rating` | Top rated | برترین‌ها |
| `sort.relevance` | Most popular | محبوب‌ترین‌ها |
| `sort.size` | Largest installs | بزرگ‌ترین حجم نصب |
| `sort.title` | A–Z | الف تا ی |

## The source picker

| key | English | Persian |
| --- | --- | --- |
| `sources.browserNote` | Each part opens a host's page, then you type its file link with the controller. | هر قسمت صفحهٔ یک میزبان را باز می‌کند و بعد نشانی فایلش را با دسته می‌نویسید. |
| `sources.cdnFastest` | Fastest | سریع‌ترین |
| `sources.kind.archive` | Archive | آرشیو |
| `sources.kind.image` | Game image | ایمیج بازی |
| `sources.kind.package` | Package | بسته |
| `sources.noDetails` | No details | جزئیاتی نیست |
| `sources.parts` | {count, plural, one {# part} other {# parts}} | {count, plural, one {# قسمت} other {# قسمت}} |
| `sources.recommended` | Recommended | پیشنهادی |
| `sources.section.browser` | Open in a web browser | باز کردن در مرورگر |
| `sources.section.direct` | Download in XG5 | دانلود در XG5 |
| `sources.section.dlc` | Add-ons (DLC) | افزونه‌ها (DLC) |
| `sources.section.dlcNote` | Extra content for the game, not the game itself. | محتوای اضافهٔ بازی، نه خودِ بازی. |
| `sources.section.page` | From host pages | از صفحهٔ میزبان‌ها |
| `sources.section.pageNote` | XG5 reads the file link from the page. If the host asks for a check, it sends you there. | XG5 نشانی فایل را از صفحه می‌خواند. اگر میزبان بررسی بخواهد، شما را به آنجا می‌فرستد. |
| `sources.section.versions` | Version | نسخه |
| `sources.showBrowser` | {count, plural, one {Show # web browser source} other {Show # web browser sources}} | {count, plural, one {نمایش # منبع مرورگری} other {نمایش # منبع مرورگری}} |
| `sources.speed.archive` | Many connections at once | اتصال‌های هم‌زمانِ زیاد |
| `sources.speed.mediafire` | Capped near 3 MB/s | حدود 3 MB/s محدود است |
| `sources.title` | Download source | منبع دانلود |

## Time left

| key | English | Persian |
| --- | --- | --- |
| `time.hoursMinutes` | {hours} h {minutes} min | {hours} ساعت و {minutes} دقیقه |
| `time.minutes` | {n} min | {n} دقیقه |
| `time.seconds` | {n} s | {n} ثانیه |

## Toasts

| key | English | Persian |
| --- | --- | --- |
| `toast.openDownloads` | Open Downloads | باز کردن دانلودها |
| `toast.viewGame` | View game | دیدن بازی |

## Sizes and units

| key | English | Persian |
| --- | --- | --- |
| `units.gigabytes` | {n} GB | {n} GB |
| `units.megabytes` | {n} MB | {n} MB |
| `units.millions` | {n}M | {n}M |
| `units.speed` | {n} MB/s | {n} MB/s |
| `units.thousands` | {n}K | {n}K |

## The update dialog

| key | English | Persian |
| --- | --- | --- |
| `update.available` | UPDATE AVAILABLE | به‌روزرسانی موجود است |
| `update.close` | Close | بستن |
| `update.detail` | A new version of XG5 is ready. It installs in place and reopens on its own. | نسخهٔ جدیدی از XG5 آماده است. همان‌جا نصب می‌شود و خودش دوباره باز می‌شود. |
| `update.done` | UPDATED | به‌روزرسانی شد |
| `update.failed` | UPDATE FAILED | به‌روزرسانی ناموفق بود |
| `update.install` | Update now | همین حالا به‌روزرسانی کن |
| `update.installing` | Installing… | در حال نصب… |
| `update.later` | Later | بعداً |
| `update.quit` | Close XG5 | XG5 را ببند |
| `update.reopen` | Closing. Open XG5 again from the home screen | در حال بستن. XG5 را دوباره از صفحهٔ خانه باز کنید |
| `update.reopenInstalled` | XG5 was updated to v{version}. Close it and open it again from the home screen. | XG5 به نسخهٔ {version} به‌روزرسانی شد. آن را ببندید و دوباره از صفحهٔ خانه باز کنید. |
| `update.replaceByHand` | Download XG5-PPSA07070.exfat.zip from github.com/USER/REPO, close XG5 and copy the .exfat over the old one. | XG5-PPSA07070.exfat.zip را از github.com/USER/REPO دانلود کنید، XG5 را ببندید و فایل .exfat را روی فایل قبلی کپی کنید. |
| `update.replaceFailed` | Could not replace the installed image while XG5 is running. | نشد تصویر نصب‌شده را هنگام اجرای XG5 جایگزین کنیم. |
| `update.restartConsole` | If it keeps opening the old version, restart the console. | اگر همچنان نسخهٔ قدیمی باز می‌شود، کنسول را ری‌استارت کنید. |
| `update.restarting` | Restarting XG5… | در حال ری‌استارت XG5… |
| `update.retry` | Try again | تلاش دوباره |
| `update.updating` | UPDATING | در حال به‌روزرسانی |

## The link prompt

| key | English | Persian |
| --- | --- | --- |
| `urlDialog.cancel` | Cancel | لغو |
| `urlDialog.confirm` | Confirm URL | تأیید نشانی |
| `urlDialog.controls` | Square: delete · R2: confirm · Circle: cancel | مربع: حذف · R2: تأیید · دایره: لغو |
| `urlDialog.empty` | (empty) | (خالی) |

## Version picker (PS4 / PS5)

| key | English | Persian |
| --- | --- | --- |
| `versions.name` | {platform} version | نسخهٔ {platform} |
| `versions.note.ps4` | Plays on PS5 through backward compatibility | با سازگاری پس‌رو روی PS5 اجرا می‌شود |
| `versions.note.ps5` | Runs natively on PS5 | به‌صورت بومی روی PS5 اجرا می‌شود |
| `versions.recommended` | Recommended · runs natively on PS5 | پیشنهادی · به‌صورت بومی روی PS5 اجرا می‌شود |
| `versions.sources` | {count, plural, one {# source} other {# sources}} | {count, plural, one {# منبع} other {# منبع}} |
| `versions.thisPage` | This page | این صفحه |
| `versions.title` | Choose version | انتخاب نسخه |

**416 strings.**

## Stays in English on purpose

| what | why |
| --- | --- |
| Game titles, developer and publisher names | the store's own words; the app says it keeps them |
| XG5, ShadowMount, kstuff, PKG, PS4, PS5, Metacritic, Vikingfile, MediaFire | product and file-format names |
| The download labels (Base, Update v1.58, Backport, DLC Pack, exFAT, PFS, FFPKG, DUMP, GOTY) | they come from the catalog and say what the file is. The app matches `DLC` in a label to put an add-on in its own section, so translating them would break that. Say the word and they can be Persian too, with the DLC rule changed to match the Persian word. |
| The host name of a download (Source 1) | it is a name we chose; nothing in the app translates host names |
| Errors the console itself writes | they are matched word for word to work out what went wrong, so the app shows them as they came |

## What has to change in the app

1. **`native/i18n/locales/fa.json`** — the file above, written as the app's other locales are.
2. **`native/i18n/locales.js`** — Persian added to the locale list, with its date and list forms:
   `{d} {MMM} {y}` for the date, the Persian names of the Gregorian months
   (ژانویه، فوریه، مارس، آوریل، مه، ژوئن، ژوئیه، اوت، سپتامبر، اکتبر، نوامبر، دسامبر),
   and `، ` / ` و ` for a list.
3. **The plural rule** — nothing to do. Persian counts like English (`one` for 1, `other` for the
   rest), so the fallback already gives the right categories and every count reads correctly.
4. **Right to left** — Persian is marked `rtl`, so the layout mirrors: the app already mirrors for
   Arabic and Urdu.
5. **The font** — nothing to do. Noto Sans Arabic, the runtime font the app already ships for
   Arabic and Urdu, has all 256 Arabic-block characters, Persian letters included, and HarfBuzz
   shapes Persian with it: بازی, کتاب, گنج and چای all join correctly, and پ گ چ ژ each keep their own
   Persian shape rather than the Arabic one. The Latin font is not asked for them at all, because
   every Arabic-script character goes to the runtime shaper.
6. **The other locales** — each language screen names every language, so each of the other twelve
   locale files gains a `language.name.fa` line (Persian in that language).

## One judgement call to make

**The date.** The app shows a Gregorian date with the month name in the app's language — Arabic and
Urdu do exactly that, with Arabic month names. Persian months (فروردین, اردیبهشت, …) belong to the
Solar Hijri calendar, so naming them under a Gregorian date would print a day that does not match.
The sheet uses the Persian names of the Gregorian months (ژانویه, فوریه, …), which is the same choice
Arabic and Urdu make. If you would rather have the Jalali calendar, that is a small change to
`native/i18n/format.js` — say so and it goes in.

## After approval

The list is written to a file the app can read. It is not applied to the app yet: this sheet
waits for your approval first.
