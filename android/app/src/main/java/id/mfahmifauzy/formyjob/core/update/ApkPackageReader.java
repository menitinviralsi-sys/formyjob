package id.mfahmifauzy.formyjob.core.update;

import java.io.File;
import java.io.IOException;

public interface ApkPackageReader {
    ApkPackageInfo read(File apkFile) throws IOException;
}
